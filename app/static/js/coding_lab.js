/**
 * SmartLearn CodeLearn-style 2-Column Interactive Coding Lab Controller
 * - Trình soạn thảo CodeMirror 5 (Python 3, phím tắt Ctrl+Enter / Ctrl+Shift+Enter)
 * - Quản lý vòng đời Pyodide Web Worker với cơ chế ngắt cứng `worker.terminate()`
 *   sau `timeLimitSec` (mặc định 3 giây) cho từng Test Case
 * - Hỗ trợ 2 chế độ:
 *     1) Chạy thử Test Mẫu / Custom Input trực tiếp trên trình duyệt (không phạt f_p)
 *     2) Nộp bài & Chấm toàn bộ Test Cases (Mẫu + Ẩn) qua `/api/coding/{id}/submit`
 */
(function () {
    function normalizeOutput(text) {
        if (text === null || text === undefined) return "";
        const lines = String(text).replace(/\r\n/g, "\n").replace(/\r/g, "\n")
            .split("\n")
            .map(function (l) { return l.replace(/[ \t]+$/g, ""); });
        while (lines.length > 0 && lines[0] === "") lines.shift();
        while (lines.length > 0 && lines[lines.length - 1] === "") lines.pop();
        return lines.join("\n");
    }

    function escapeHtml(str) {
        const div = document.createElement("div");
        div.textContent = str === null || str === undefined ? "" : String(str);
        return div.innerHTML;
    }

    function classifyLocalSampleError(tcResults) {
        for (let i = 0; i < tcResults.length; i++) {
            const r = tcResults[i];
            if (r.exception_type === "SyntaxError" || r.exception_type === "IndentationError" || r.exception_type === "TabError") {
                return { code: "syntax", label: "Syntax Error", badge: "bg-danger" };
            }
        }
        for (let i = 0; i < tcResults.length; i++) {
            const r = tcResults[i];
            if (r.timed_out || r.exception_type === "TimeoutError" || r.exception_type === "RecursionError" ||
                r.exception_type === "IndexError" || r.exception_type === "ZeroDivisionError") {
                return { code: "logic", label: "Logic Error", badge: "bg-warning text-dark" };
            }
            if (r.exception_type) {
                return { code: "application", label: "Application Error", badge: "bg-info text-dark" };
            }
        }
        const anyFailed = tcResults.some(function (r) { return !r.passed; });
        if (anyFailed) {
            return { code: "logic", label: "Logic Error (Sai Output)", badge: "bg-warning text-dark" };
        }
        return null;
    }

    document.addEventListener("DOMContentLoaded", function () {
        const configEl = document.getElementById("coding-lab-config");
        if (!configEl) return;

        const config = JSON.parse(configEl.textContent);
        const exerciseId = config.exerciseId;
        const timeLimitSec = Math.max(1, Number(config.timeLimitSec || 3));
        const starterCode = config.starterCode || "";

        // Render Markdown đề bài ở cột trái
        const problemDataEl = document.getElementById("problem-md-data");
        const problemTargetEl = document.getElementById("problem-rendered-md");
        if (problemDataEl && problemTargetEl && window.SmartLearnMarkdown) {
            try {
                window.SmartLearnMarkdown.renderInto(problemTargetEl, JSON.parse(problemDataEl.textContent));
            } catch (e) {
                console.error("Lỗi render đề bài Markdown:", e);
            }
        }

        // Khởi tạo CodeMirror 5 trên textarea#code-editor
        const textarea = document.getElementById("code-editor");
        let editor = null;
        if (textarea && window.CodeMirror) {
            editor = window.CodeMirror.fromTextArea(textarea, {
                mode: { name: "python", version: 3, singleLineStringErrors: false },
                theme: "dracula",
                lineNumbers: true,
                indentUnit: 4,
                tabSize: 4,
                indentWithTabs: false,
                matchBrackets: true,
                lineWrapping: false,
                extraKeys: {
                    "Tab": function (cm) {
                        if (cm.somethingSelected()) {
                            cm.indentSelection("add");
                        } else {
                            cm.replaceSelection("    ", "end");
                        }
                    },
                    "Shift-Tab": function (cm) {
                        cm.indentSelection("subtract");
                    },
                    "Ctrl-Enter": function () {
                        triggerRunSample();
                    },
                    "Cmd-Enter": function () {
                        triggerRunSample();
                    },
                    "Ctrl-Shift-Enter": function () {
                        triggerSubmitAll();
                    }
                }
            });
            editor.setSize("100%", "380px");
        }

        function getCode() {
            return editor ? editor.getValue() : (textarea ? textarea.value : "");
        }

        function setCode(val) {
            if (editor) {
                editor.setValue(val);
            } else if (textarea) {
                textarea.value = val;
            }
        }

        // Nút khôi phục Starter Code
        const resetBtn = document.getElementById("btn-reset-starter");
        if (resetBtn) {
            resetBtn.addEventListener("click", function () {
                if (confirm("Khôi phục khung mã khởi tạo (Starter Code) ban đầu?")) {
                    setCode(starterCode);
                }
            });
        }

        // Quản lý Pyodide Web Worker
        const statusBadge = document.getElementById("pyodide-status-badge");
        const btnRunSample = document.getElementById("btn-run-sample");
        const btnRunCustom = document.getElementById("btn-run-custom");
        const btnSubmit = document.getElementById("btn-submit-code");
        const outputContainer = document.getElementById("judge-results-panel");

        let worker = null;
        let workerReady = false;
        let workerInitializing = false;
        let reqCounter = 0;
        const pendingResolvers = {};
        let cachedTestSuite = null;

        function setWorkerStatus(state, text) {
            if (!statusBadge) return;
            const classes = {
                loading: "badge bg-warning-subtle text-warning-emphasis border border-warning-subtle",
                ready: "badge bg-success-subtle text-success border border-success-subtle",
                running: "badge bg-info-subtle text-info-emphasis border border-info-subtle",
                error: "badge bg-danger-subtle text-danger border border-danger-subtle"
            };
            statusBadge.className = classes[state] || classes.loading;
            statusBadge.innerHTML = text;
        }

        function spawnWorker() {
            if (worker) {
                try { worker.terminate(); } catch (_) {}
            }
            workerReady = false;
            workerInitializing = true;
            setWorkerStatus("loading", '<span class="spinner-border spinner-border-sm me-1"></span> Đang tải Python 3 (Pyodide)...');

            worker = new Worker("/static/js/pyodide_worker.js");
            worker.onmessage = function (ev) {
                const msg = ev.data || {};
                if (msg.type === "ready") {
                    workerReady = true;
                    workerInitializing = false;
                    setWorkerStatus(
                        "ready",
                        '<i class="bi bi-check-circle-fill"></i> Python ' + escapeHtml(msg.pythonVersion || "3") +
                        " (Pyodide Worker • Timeout " + timeLimitSec + "s)"
                    );
                    if (pendingResolvers["__init__"]) {
                        pendingResolvers["__init__"].resolve(true);
                        delete pendingResolvers["__init__"];
                    }
                } else if (msg.type === "init_error") {
                    workerReady = false;
                    workerInitializing = false;
                    setWorkerStatus("error", '<i class="bi bi-exclamation-triangle-fill"></i> Lỗi tải Pyodide CDN');
                    if (pendingResolvers["__init__"]) {
                        pendingResolvers["__init__"].reject(new Error(msg.error || "Không thể khởi tạo Pyodide."));
                        delete pendingResolvers["__init__"];
                    }
                } else if (msg.type === "single_result") {
                    const entry = pendingResolvers[msg.requestId];
                    if (entry) {
                        clearTimeout(entry.timer);
                        delete pendingResolvers[msg.requestId];
                        entry.resolve(Object.assign({ timed_out: false }, msg.result));
                    }
                }
            };

            worker.onerror = function (err) {
                workerReady = false;
                workerInitializing = false;
                setWorkerStatus("error", '<i class="bi bi-x-octagon-fill"></i> Worker gặp sự cố');
                if (pendingResolvers["__init__"]) {
                    pendingResolvers["__init__"].reject(new Error(err.message || "Lỗi Web Worker."));
                    delete pendingResolvers["__init__"];
                }
            };

            worker.postMessage({ type: "init" });
        }

        function waitForWorkerReady() {
            if (workerReady && worker) return Promise.resolve(true);
            if (!worker && !workerInitializing) {
                spawnWorker();
            }
            return new Promise(function (resolve, reject) {
                pendingResolvers["__init__"] = { resolve: resolve, reject: reject };
                if (!workerInitializing && !workerReady) {
                    spawnWorker();
                }
            });
        }

        async function runSingleInWorker(code, inputData, forceStdin) {
            await waitForWorkerReady();
            const requestId = "req_" + (++reqCounter);
            const limitMs = timeLimitSec * 1000;

            return new Promise(function (resolve) {
                const timer = setTimeout(function () {
                    delete pendingResolvers[requestId];
                    // Ngắt cứng Web Worker đang treo do lặp vô hạn và khởi tạo lại Worker sạch
                    spawnWorker();
                    resolve({
                        actual_output: "",
                        exception_type: "TimeoutError",
                        exception_message: "Quá giới hạn thời gian thực thi " + timeLimitSec + " giây (nghi ngờ vòng lặp vô hạn).",
                        timed_out: true,
                        runtime_ms: limitMs
                    });
                }, limitMs);

                pendingResolvers[requestId] = {
                    resolve: resolve,
                    timer: timer
                };

                worker.postMessage({
                    type: "run_single",
                    requestId: requestId,
                    code: code,
                    inputData: inputData,
                    forceStdin: Boolean(forceStdin)
                });
            });
        }

        async function fetchTestSuite() {
            if (cachedTestSuite) return cachedTestSuite;
            const resp = await fetch("/api/coding/" + exerciseId + "/test-suite", {
                headers: { "Accept": "application/json" }
            });
            if (!resp.ok) {
                throw new Error("Không thể tải bộ Test Cases (HTTP " + resp.status + ").");
            }
            cachedTestSuite = await resp.json();
            return cachedTestSuite;
        }

        function setButtonsBusy(isBusy) {
            [btnRunSample, btnRunCustom, btnSubmit].forEach(function (b) {
                if (b) b.disabled = isBusy;
            });
        }

        function renderCaseCardsHtml(cases) {
            if (!cases || cases.length === 0) return "";
            let html = '<div class="d-flex flex-column gap-2 mt-3">';
            cases.forEach(function (tc) {
                const borderCls = tc.passed ? "border-success" : "border-danger";
                const iconHtml = tc.passed
                    ? '<i class="bi bi-check-circle-fill text-success"></i>'
                    : '<i class="bi bi-x-circle-fill text-danger"></i>';
                const lockBadge = tc.is_hidden
                    ? '<span class="badge bg-dark-subtle text-dark border ms-1"><i class="bi bi-lock-fill"></i> Test ẩn</span>'
                    : '<span class="badge bg-light text-secondary border ms-1">Test mẫu</span>';
                const timeBadge = '<span class="text-muted small ms-auto">' + (tc.runtime_ms || 0) + ' ms</span>';

                html += '<div class="card border ' + borderCls + ' shadow-none">';
                html += '  <div class="card-header bg-white py-2 px-3 d-flex align-items-center gap-2 small fw-semibold">';
                html += '    ' + iconHtml + ' <span>Test #' + tc.index + ': ' + escapeHtml(tc.description || "") + '</span>' + lockBadge + timeBadge;
                html += '  </div>';

                if (tc.is_hidden) {
                    html += '  <div class="card-body py-2 px-3 bg-light small text-muted">';
                    if (tc.passed) {
                        html += 'Đã vượt qua Test Case kiểm tra biên ẩn.';
                    } else if (tc.timed_out) {
                        html += '<span class="text-danger fw-semibold">TimeoutError:</span> Vượt quá giới hạn ' + timeLimitSec + ' giây trên Test Case ẩn.';
                    } else if (tc.exception_type) {
                        html += '<span class="text-danger fw-semibold">' + escapeHtml(tc.exception_type) + ':</span> Mã văng ngoại lệ khi chạy Test Case ẩn.';
                    } else {
                        html += '<span class="text-danger">Kết quả đầu ra chưa khớp trên Test Case ẩn (đầu vào & đáp án được bảo mật chống hardcode).</span>';
                    }
                    html += '  </div>';
                } else {
                    html += '  <div class="card-body py-2 px-3 bg-light small">';
                    if (tc.input_data) {
                        html += '    <div class="mb-1"><span class="text-muted">Đầu vào / Lệnh gọi:</span> <code class="text-dark">' + escapeHtml(tc.input_data) + '</code></div>';
                    }
                    html += '    <div class="row g-2">';
                    html += '      <div class="col-md-6"><div class="text-muted">Kỳ vọng (Expected):</div><pre class="judge-io-box mb-0">' + escapeHtml(tc.expected_output || "") + '</pre></div>';
                    html += '      <div class="col-md-6"><div class="text-muted">Thực tế (Actual):</div><pre class="judge-io-box mb-0 ' + (tc.passed ? "text-success" : "text-danger") + '">' +
                        escapeHtml(tc.exception_type ? (tc.exception_type + ": " + (tc.exception_message || "")) : (tc.actual_output || "")) + '</pre></div>';
                    html += '    </div>';
                    html += '  </div>';
                }
                html += '</div>';
            });
            html += '</div>';
            return html;
        }

        async function triggerRunSample() {
            if (!outputContainer) return;
            const code = getCode();
            setButtonsBusy(true);
            outputContainer.innerHTML = '<div class="p-3 text-muted small"><span class="spinner-border spinner-border-sm text-info me-2"></span>Đang thực thi Test Cases mẫu trên Pyodide Web Worker...</div>';

            try {
                const suite = await fetchTestSuite();
                const sampleCases = (suite.test_cases || []).filter(function (c) { return !c.is_hidden; });
                setWorkerStatus("running", '<span class="spinner-border spinner-border-sm me-1"></span> Đang chạy Test mẫu...');

                const evaluated = [];
                for (let i = 0; i < sampleCases.length; i++) {
                    const tc = sampleCases[i];
                    const res = await runSingleInWorker(code, tc.input_data || "", false);
                    const actualNorm = normalizeOutput(res.actual_output);
                    const expectedNorm = normalizeOutput(tc.expected_output);
                    const passed = !res.timed_out && !res.exception_type && (actualNorm === expectedNorm);
                    evaluated.push({
                        index: i + 1,
                        description: tc.description || ("Test mẫu #" + (i + 1)),
                        is_hidden: false,
                        passed: passed,
                        timed_out: res.timed_out,
                        exception_type: res.exception_type,
                        exception_message: res.exception_message,
                        input_data: tc.input_data,
                        expected_output: expectedNorm,
                        actual_output: actualNorm,
                        runtime_ms: res.runtime_ms
                    });
                }

                if (workerReady) {
                    setWorkerStatus("ready", '<i class="bi bi-check-circle-fill"></i> Pyodide Worker Sẵn sàng (Timeout ' + timeLimitSec + 's)');
                }

                const passedCount = evaluated.filter(function (x) { return x.passed; }).length;
                const localErr = classifyLocalSampleError(evaluated);
                const headerCls = (passedCount === evaluated.length && evaluated.length > 0) ? "alert-success" : "alert-warning";
                let errHtml = "";
                if (localErr) {
                    errHtml = '<span class="badge ' + localErr.badge + ' ms-2">' + escapeHtml(localErr.label) + '</span>';
                }

                outputContainer.innerHTML =
                    '<div class="alert ' + headerCls + ' py-2 px-3 mb-2 small d-flex flex-wrap justify-content-between align-items-center">' +
                    '  <div><strong>Chạy thử Test Mẫu (Client Pyodide):</strong> Vượt qua <strong>' + passedCount + '/' + evaluated.length + '</strong> Test mẫu ' + errHtml + '</div>' +
                    '  <span class="text-muted">Chế độ chạy thử không tính vào số lần nộp sai f_p</span>' +
                    '</div>' +
                    renderCaseCardsHtml(evaluated);
            } catch (err) {
                outputContainer.innerHTML =
                    '<div class="alert alert-danger py-2 px-3 mb-0 small"><i class="bi bi-exclamation-octagon-fill"></i> ' +
                    escapeHtml(err.message || String(err)) + '</div>';
            } finally {
                setButtonsBusy(false);
            }
        }

        async function triggerRunCustom() {
            if (!outputContainer) return;
            const code = getCode();
            const customInputEl = document.getElementById("custom-stdin-input");
            const customInput = customInputEl ? customInputEl.value : "";

            setButtonsBusy(true);
            outputContainer.innerHTML = '<div class="p-3 text-muted small"><span class="spinner-border spinner-border-sm text-secondary me-2"></span>Đang chạy mã với dữ liệu đầu vào tùy chỉnh...</div>';
            try {
                const res = await runSingleInWorker(code, customInput, true);
                if (workerReady) {
                    setWorkerStatus("ready", '<i class="bi bi-check-circle-fill"></i> Pyodide Worker Sẵn sàng (Timeout ' + timeLimitSec + 's)');
                }
                const hasErr = Boolean(res.timed_out || res.exception_type);
                outputContainer.innerHTML =
                    '<div class="card border ' + (hasErr ? "border-danger" : "border-secondary") + '">' +
                    '  <div class="card-header bg-white py-2 px-3 small fw-bold d-flex justify-content-between">' +
                    '    <span>Kết quả Chạy Custom Console</span>' +
                    '    <span class="text-muted">' + (res.runtime_ms || 0) + ' ms</span>' +
                    '  </div>' +
                    '  <div class="card-body py-2 px-3 bg-dark text-light">' +
                    '    <pre class="mb-0 small text-wrap" style="color:' + (hasErr ? "#fca5a5" : "#e2e8f0") + ';">' +
                    escapeHtml(hasErr ? ((res.exception_type || "Error") + ": " + (res.exception_message || "")) : (res.actual_output || "(Không có dữ liệu in ra stdout)")) +
                    '</pre>' +
                    '  </div>' +
                    '</div>';
            } catch (err) {
                outputContainer.innerHTML =
                    '<div class="alert alert-danger py-2 px-3 mb-0 small">' + escapeHtml(err.message || String(err)) + '</div>';
            } finally {
                setButtonsBusy(false);
            }
        }

        async function triggerSubmitAll() {
            if (!outputContainer) return;
            const code = getCode();
            setButtonsBusy(true);
            outputContainer.innerHTML =
                '<div class="p-3 text-muted small"><span class="spinner-border spinner-border-sm text-primary me-2"></span>' +
                'Đang chấm toàn bộ Test Cases (Mẫu + Ẩn) qua Pyodide Worker & đối chiếu máy chủ...</div>';

            try {
                const suite = await fetchTestSuite();
                const allCases = suite.test_cases || [];
                setWorkerStatus("running", '<span class="spinner-border spinner-border-sm me-1"></span> Đang chấm ' + allCases.length + ' Test Cases...');

                const executionResults = [];
                for (let i = 0; i < allCases.length; i++) {
                    const tc = allCases[i];
                    const res = await runSingleInWorker(code, tc.input_data || "", false);
                    executionResults.push({
                        test_case_id: tc.id,
                        actual_output: res.actual_output || "",
                        exception_type: res.exception_type,
                        exception_message: res.exception_message,
                        timed_out: Boolean(res.timed_out),
                        runtime_ms: res.runtime_ms || 0
                    });
                }

                if (workerReady) {
                    setWorkerStatus("ready", '<i class="bi bi-check-circle-fill"></i> Pyodide Worker Sẵn sàng (Timeout ' + timeLimitSec + 's)');
                }

                const resp = await fetch("/api/coding/" + exerciseId + "/submit", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "Accept": "application/json"
                    },
                    body: JSON.stringify({
                        code: code,
                        execution_results: executionResults
                    })
                });

                const graded = await resp.json();
                if (!resp.ok) {
                    throw new Error(graded.detail || ("Lỗi máy chủ HTTP " + resp.status));
                }

                // Cập nhật huy hiệu bằng chứng trực tiếp trên giao diện
                const epEl = document.getElementById("live-evidence-ep");
                const rpEl = document.getElementById("live-best-rp");
                const fpEl = document.getElementById("live-fail-fp");
                if (epEl) epEl.textContent = (graded.effective_evidence * 100).toFixed(1) + "%";
                if (rpEl) rpEl.textContent = (graded.best_pass_rate * 100).toFixed(0) + "%";
                if (fpEl) fpEl.textContent = String(graded.fail_count);

                const bannerCls = graded.all_passed ? "alert-success" : "alert-danger";
                const errorBadgeHtml = graded.detected_error_short
                    ? '<span class="badge bg-danger ms-2"><i class="bi bi-bug-fill"></i> ' + escapeHtml(graded.detected_error_short) + '</span>'
                    : '<span class="badge bg-success ms-2"><i class="bi bi-award-fill"></i> All Tests Passed</span>';

                const snap = graded.mastery_snapshot;
                const snapHtml = snap
                    ? '<div class="mt-2 pt-2 border-top small">' +
                      '  <i class="bi bi-speedometer2"></i> Hồ sơ Chủ đề cập nhật: ' +
                      '  <code>M_th=' + snap.theory_m + '%</code> &bull; ' +
                      '  <code>M_code=' + snap.code_m + '%</code> &bull; ' +
                      '  <code>C=' + snap.confidence_c + '</code> &bull; ' +
                      '  <strong><code>M=' + snap.effective_m + '%</code></strong> ' +
                      '  <span class="badge bg-dark ms-1">' + escapeHtml(snap.mastery_status) + '</span>' +
                      (snap.gap_type && snap.gap_type !== "none"
                          ? ' <span class="badge bg-warning text-dark ms-1">' + escapeHtml(snap.gap_type) + '</span>'
                          : '') +
                      '</div>'
                    : "";

                outputContainer.innerHTML =
                    '<div class="alert ' + bannerCls + ' py-3 px-3 mb-2 small">' +
                    '  <div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-1">' +
                    '    <div class="fw-bold fs-6">Kết quả Chấm Điểm: ' + graded.passed_count + '/' + graded.total_count +
                    ' Test Cases (' + graded.score_percent + '%) ' + errorBadgeHtml + '</div>' +
                    '    <div class="small">Bằng chứng <code>e_p</code> = <strong>' + graded.effective_evidence + '</strong> ' +
                    '      (<code>r_p</code>=' + graded.best_pass_rate + ', <code>&eta;_p</code>=' + graded.penalty_eta +
                    ', <code>f_p</code>=' + graded.fail_count + ')</div>' +
                    '  </div>' +
                    '  <div><i class="bi bi-lightbulb-fill"></i> ' + escapeHtml(graded.diagnostic_message || "") + '</div>' +
                    snapHtml +
                    '</div>' +
                    renderCaseCardsHtml(graded.test_results || []);
            } catch (err) {
                outputContainer.innerHTML =
                    '<div class="alert alert-danger py-2 px-3 mb-0 small"><i class="bi bi-exclamation-triangle-fill"></i> ' +
                    escapeHtml(err.message || String(err)) + '</div>';
            } finally {
                setButtonsBusy(false);
            }
        }

        if (btnRunSample) btnRunSample.addEventListener("click", triggerRunSample);
        if (btnRunCustom) btnRunCustom.addEventListener("click", triggerRunCustom);
        if (btnSubmit) btnSubmit.addEventListener("click", triggerSubmitAll);

        // Khởi động sẵn Pyodide Worker dưới nền ngay khi mở màn hình Thực hành Gõ Code
        spawnWorker();
    });
})();
