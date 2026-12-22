/**
 * SmartLearn Pyodide Web Worker (Python 3 WebAssembly Sandbox)
 * Chạy mã Python 3 cô lập hoàn toàn khỏi luồng UI chính và máy chủ.
 * - Ưu tiên tải Pyodide ngay trên server (`/static/pyodide/`) để chạy ổn định khi mạng yếu/offline,
 *   và tự động fallback sang jsDelivr CDN nếu máy chủ chưa có bản local.
 * - Tự động nạp theo yêu cầu các thư viện khoa học dữ liệu (numpy, pandas, scikit-learn, scipy, sqlite3).
 * - Nếu sinh viên viết vòng lặp vô hạn (while True), luồng chính sẽ gọi worker.terminate()
 *   đúng sau `time_limit_sec` (mặc định 3 giây) mà không làm treo trình duyệt.
 */

const LOCAL_PYODIDE_INDEX_URL = new URL("/static/pyodide/", self.location.origin).href;
const CDN_PYODIDE_INDEX_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";

const IMPORT_TO_PYODIDE_PKG = {
    numpy: "numpy",
    pandas: "pandas",
    sklearn: "scikit-learn",
    scipy: "scipy",
    sqlite3: "sqlite3",
};

let pyodideInstance = null;
let pyodideSource = "local";
let initPromise = null;
const loadedPackages = new Set();

const PYTHON_HARNESS_CODE = `
import ast
import io
import json
import sys
import time

def _smartlearn_execute_case(student_code: str, tc_input: str, force_stdin: bool = False) -> str:
    uses_stdin = bool(force_stdin)
    try:
        tree = ast.parse(student_code)
        if not uses_stdin:
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "input":
                    uses_stdin = True
                elif isinstance(node, ast.Attribute) and node.attr in {"stdin", "readline", "readlines"}:
                    uses_stdin = True
    except SyntaxError as exc:
        return json.dumps({
            "actual_output": "",
            "exception_type": type(exc).__name__,
            "exception_message": f"Dòng {exc.lineno}: {exc.msg}",
            "runtime_ms": 0,
        })

    t0 = time.perf_counter()
    stdout_buf = io.StringIO()
    orig_stdout = sys.stdout
    orig_stdin = sys.stdin
    ns = {"__name__": "__main__"}

    try:
        sys.stdout = stdout_buf
        if uses_stdin:
            stdin_text = tc_input or ""
            if stdin_text and not stdin_text.endswith("\\n"):
                stdin_text += "\\n"
            sys.stdin = io.StringIO(stdin_text)
            exec(compile(student_code, "<student_code>", "exec"), ns)
        else:
            sys.stdin = io.StringIO("")
            exec(compile(student_code, "<student_code>", "exec"), ns)
            if tc_input and tc_input.strip():
                stdout_buf.seek(0)
                stdout_buf.truncate(0)
                exec(compile(tc_input, "<test_case>", "exec"), ns)
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        sys.stdout = orig_stdout
        return json.dumps({
            "actual_output": stdout_buf.getvalue(),
            "exception_type": None,
            "exception_message": None,
            "runtime_ms": elapsed_ms,
        })
    except BaseException as exc:
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        sys.stdout = orig_stdout
        exc_name = "RuntimeError" if isinstance(exc, SystemExit) else type(exc).__name__
        return json.dumps({
            "actual_output": stdout_buf.getvalue(),
            "exception_type": exc_name,
            "exception_message": str(exc),
            "runtime_ms": elapsed_ms,
        })
    finally:
        sys.stdin = orig_stdin
        sys.stdout = orig_stdout
`;

function detectNeededPackages(sourceText) {
    const text = String(sourceText || "");
    const needed = new Set();
    const re = /^\s*(?:import|from)\s+([a-zA-Z0-9_]+)/gm;
    let m;
    while ((m = re.exec(text)) !== null) {
        const mod = m[1];
        if (Object.prototype.hasOwnProperty.call(IMPORT_TO_PYODIDE_PKG, mod)) {
            needed.add(IMPORT_TO_PYODIDE_PKG[mod]);
        }
    }
    return Array.from(needed);
}

async function bootPyodideFrom(indexURL) {
    importScripts(indexURL + "pyodide.js");
    const pyodide = await self.loadPyodide({
        indexURL: indexURL,
    });
    await pyodide.runPythonAsync(PYTHON_HARNESS_CODE);
    return pyodide;
}

async function ensurePyodideReady() {
    if (pyodideInstance) {
        return pyodideInstance;
    }
    if (!initPromise) {
        initPromise = (async () => {
            try {
                const localPy = await bootPyodideFrom(LOCAL_PYODIDE_INDEX_URL);
                pyodideSource = "local";
                pyodideInstance = localPy;
                return localPy;
            } catch (localErr) {
                // Fallback sang CDN nếu server chưa tải thư mục /static/pyodide/
                const cdnPy = await bootPyodideFrom(CDN_PYODIDE_INDEX_URL);
                pyodideSource = "cdn";
                pyodideInstance = cdnPy;
                return cdnPy;
            }
        })();
    }
    return initPromise;
}

async function ensurePackagesForCode(pyodide, sourceText) {
    const needed = detectNeededPackages(sourceText).filter((pkg) => !loadedPackages.has(pkg));
    if (needed.length === 0) {
        return [];
    }
    await pyodide.loadPackage(needed);
    for (const pkg of needed) {
        loadedPackages.add(pkg);
    }
    return needed;
}

self.onmessage = async function (event) {
    const data = event.data || {};
    const msgType = data.type;

    if (msgType === "init") {
        try {
            const pyodide = await ensurePyodideReady();
            const pyVer = pyodide.runPython("import platform; platform.python_version()");
            self.postMessage({
                type: "ready",
                pythonVersion: pyVer,
                source: pyodideSource,
            });
        } catch (err) {
            initPromise = null;
            self.postMessage({
                type: "init_error",
                error: err && err.message ? err.message : String(err),
            });
        }
        return;
    }

    if (msgType === "prepare_packages") {
        const requestId = data.requestId;
        try {
            const pyodide = await ensurePyodideReady();
            const combined = String(data.code || "") + "\n" + String(data.extraCode || "");
            const loaded = await ensurePackagesForCode(pyodide, combined);
            self.postMessage({
                type: "packages_ready",
                requestId: requestId,
                packages: loaded,
            });
        } catch (err) {
            self.postMessage({
                type: "packages_error",
                requestId: requestId,
                error: err && err.message ? err.message : String(err),
            });
        }
        return;
    }

    if (msgType === "run_single") {
        const requestId = data.requestId;
        try {
            const pyodide = await ensurePyodideReady();
            const codeText = String(data.code || "");
            const inputText = String(data.inputData || "");
            await ensurePackagesForCode(pyodide, codeText + "\n" + inputText);
            const execFn = pyodide.globals.get("_smartlearn_execute_case");
            const rawJson = execFn(codeText, inputText, Boolean(data.forceStdin));
            execFn.destroy();
            const parsed = JSON.parse(rawJson);
            self.postMessage({
                type: "single_result",
                requestId: requestId,
                result: parsed,
            });
        } catch (err) {
            self.postMessage({
                type: "single_result",
                requestId: requestId,
                result: {
                    actual_output: "",
                    exception_type: "WorkerRuntimeError",
                    exception_message: err && err.message ? err.message : String(err),
                    runtime_ms: 0,
                },
            });
        }
    }
};
