/**
 * SmartLearn Markdown + Highlight.js Renderer
 * Sử dụng Marked.js + DOMPurify (nếu CDN sẵn sàng) kết hợp Highlight.js để tô màu cú pháp mã nguồn
 * và tự động gắn nút "Sao chép" lên từng khối code.
 */
(function () {
    function configureMarked() {
        if (window.marked && typeof window.marked.setOptions === "function") {
            window.marked.setOptions({
                gfm: true,
                breaks: false
            });
        }
    }

    function attachCopyButtons(container) {
        const preBlocks = container.querySelectorAll("pre");
        preBlocks.forEach(function (pre) {
            if (pre.querySelector(".sl-copy-code-btn")) return;
            pre.classList.add("position-relative");
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "btn btn-sm btn-dark sl-copy-code-btn";
            btn.innerHTML = '<i class="bi bi-clipboard"></i> Sao chép';
            btn.addEventListener("click", function () {
                const codeEl = pre.querySelector("code");
                const text = codeEl ? codeEl.innerText : pre.innerText;
                if (navigator.clipboard) {
                    navigator.clipboard.writeText(text).then(function () {
                        btn.innerHTML = '<i class="bi bi-check2 text-info"></i> Đã chép';
                        setTimeout(function () {
                            btn.innerHTML = '<i class="bi bi-clipboard"></i> Sao chép';
                        }, 1800);
                    });
                }
            });
            pre.appendChild(btn);
        });
    }

    function renderMarkdownInto(container, rawMarkdown) {
        if (!container) return;
        const mdText = rawMarkdown || "";
        if (
            window.marked
            && typeof window.marked.parse === "function"
            && window.DOMPurify
            && typeof window.DOMPurify.sanitize === "function"
        ) {
            configureMarked();
            const html = window.DOMPurify.sanitize(window.marked.parse(mdText));
            container.innerHTML = html;
        } else {
            container.innerHTML = "";
            const fallbackPre = document.createElement("pre");
            fallbackPre.className = "markdown-fallback";
            fallbackPre.textContent = mdText;
            container.appendChild(fallbackPre);
        }

        if (window.hljs) {
            container.querySelectorAll("pre code").forEach(function (block) {
                window.hljs.highlightElement(block);
            });
        }

        container.querySelectorAll("table").forEach(function (tbl) {
            tbl.classList.add("table", "table-bordered", "table-sm", "align-middle", "my-3");
        });

        attachCopyButtons(container);
    }

    function escapeHtml(str) {
        return String(str || "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;");
    }

    function renderInlineMarkdown(el) {
        if (!el || el.dataset.mdRendered === "1") return;
        const raw = el.textContent || "";
        if (
            window.marked
            && typeof window.marked.parseInline === "function"
            && window.DOMPurify
            && typeof window.DOMPurify.sanitize === "function"
        ) {
            configureMarked();
            const html = window.DOMPurify.sanitize(window.marked.parseInline(raw));
            el.innerHTML = html;
        } else {
            // Fallback offline không cần CDN: render `inline code` và **bold** an toàn
            let safe = escapeHtml(raw);
            safe = safe.replace(/`([^`]+)`/g, "<code>$1</code>");
            safe = safe.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
            el.innerHTML = safe;
        }
        el.dataset.mdRendered = "1";
    }

    window.SmartLearnMarkdown = {
        renderInto: renderMarkdownInto,
        renderInline: renderInlineMarkdown
    };

    document.addEventListener("DOMContentLoaded", function () {
        const scriptData = document.getElementById("lesson-md-data");
        const target = document.getElementById("lesson-rendered-md");
        if (scriptData && target) {
            try {
                const rawMd = JSON.parse(scriptData.textContent);
                renderMarkdownInto(target, rawMd);
            } catch (err) {
                console.error("Không thể phân tích dữ liệu Markdown bài giảng:", err);
            }
        }
        document.querySelectorAll(".sl-md-inline").forEach(renderInlineMarkdown);
    });
})();
