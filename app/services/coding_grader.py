"""
Phân hệ Chấm điểm Thực hành Gõ Code kiểu CodeLearn & Bắt lỗi Thực thi (Chặng 3).

Kiến trúc thực thi cô lập & an toàn:
1. Trình duyệt chạy Python 3 trong `Pyodide Web Worker` (timeout cứng 3 giây bằng `worker.terminate()`)
   trên bộ Test Cases mẫu & ẩn (máy khách KHÔNG bao giờ nhận `expected_output` của Test Case ẩn).
2. Máy chủ (`coding_grader.py`) phân tích cây cú pháp tĩnh `ast.parse` (không thực thi mã không tin cậy
   trên OS máy chủ), đối chiếu `actual_output` với `CodingTestCase.expected_output` trong MySQL,
   ẩn chi tiết đầu vào/đầu ra của Test Case ẩn trước khi trả kết quả về UI, tự động phân loại lỗi
   (`syntax`, `logic`, `application`) và tính bằng chứng hiệu dụng `e_p = r_p * eta_p`:
     - r_p = max(r_{p,prev}, K_pass / K_total)
     - eta_p = 1.0 nếu f_p <= 3, ngược lại max(0.75, 1 / (1 + 0.10 * (f_p - 3)))
"""

from __future__ import annotations

import ast
import json
import subprocess
import sys
from typing import Any, Optional

from sqlalchemy.orm import Session

from app.models import (
    AssessmentAttempt,
    CodingExercise,
    CodingTestCase,
    StudentItemState,
    utcnow,
)
from app.services.leitner_service import sync_item_state_leitner
from app.services.quiz_grader import ERROR_TYPE_LABELS, ERROR_TYPE_SHORT_LABELS

SYNTAX_EXCEPTION_NAMES = {"SyntaxError", "IndentationError", "TabError"}
LOGIC_EXCEPTION_NAMES = {"TimeoutError", "RecursionError", "IndexError", "ZeroDivisionError"}
APPLICATION_EXCEPTION_NAMES = {
    "NameError",
    "AttributeError",
    "TypeError",
    "KeyError",
    "ValueError",
    "UnboundLocalError",
    "ImportError",
    "ModuleNotFoundError",
    "NotImplementedError",
    "EOFError",
    "RuntimeError",
}


def normalize_code_output(text: Optional[str]) -> str:
    """
    Chuẩn hóa stdout khi so khớp Test Case:
    - Đồng nhất xuống dòng `\\r\\n` / `\\r` thành `\\n`
    - Xóa khoảng trắng thừa cuối mỗi dòng và dòng trống ở đầu/cuối chuỗi,
      nhưng bảo toàn khoảng trắng thụt đầu dòng (cho các bài in bảng / hình).
    """
    if text is None:
        return ""
    cleaned = str(text).replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip(" \t") for line in cleaned.split("\n")]
    while lines and lines[0] == "":
        lines.pop(0)
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def compute_coding_penalty_eta(fail_count: int) -> float:
    """
    Hệ số điều chỉnh nộp sai quá 3 lần theo mục 7.1(4):
    - Nếu f_p <= 3: eta_p = 1.0 (cho phép debug tự nhiên 1–3 lần không bị phạt)
    - Nếu f_p > 3:  eta_p = max(0.75, 1 / (1 + 0.10 * (f_p - 3)))
    """
    if fail_count <= 3:
        return 1.0
    eta = 1.0 / (1.0 + 0.10 * (fail_count - 3))
    return round(max(0.75, eta), 4)


def compute_coding_evidence(best_pass_rate: float, fail_count: int) -> float:
    """Tính bằng chứng thực hành code e_p = r_p * eta_p trong đoạn [0.0, 1.0]."""
    clamped_r = max(0.0, min(1.0, float(best_pass_rate)))
    eta = compute_coding_penalty_eta(fail_count)
    return round(clamped_r * eta, 4)


SCIENTIFIC_IMPORT_MODULES = {"numpy", "pandas", "sklearn", "scipy"}


def detect_imported_modules(code: Optional[str]) -> set[str]:
    """Trích xuất tên top-level module được import trong mã Python bằng AST tĩnh."""
    src = (code or "").replace("\r\n", "\n")
    if not src.strip():
        return set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return set()
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name:
                    modules.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module.split(".")[0])
    return modules


def detect_required_scientific_modules(
    starter_code: Optional[str],
    solution_code: Optional[str] = None,
) -> set[str]:
    """Xác định bài tập có yêu cầu dùng thư viện khoa học dữ liệu thật (numpy/pandas/sklearn) không."""
    found = detect_imported_modules(starter_code)
    if not (found & SCIENTIFIC_IMPORT_MODULES) and solution_code:
        found |= detect_imported_modules(solution_code)
    return found & SCIENTIFIC_IMPORT_MODULES


def _is_noop_body(stmts: list[ast.stmt]) -> bool:
    """Kiểm tra thân hàm/phương thức có phải chỉ chứa docstring, `pass`, `...` hoặc `NotImplementedError`."""
    meaningful = []
    for idx, st in enumerate(stmts):
        if (
            idx == 0
            and isinstance(st, ast.Expr)
            and isinstance(st.value, ast.Constant)
            and isinstance(st.value.value, str)
        ):
            continue
        if isinstance(st, ast.Pass):
            continue
        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant) and st.value.value is Ellipsis:
            continue
        if isinstance(st, ast.Raise):
            exc = st.exc
            if isinstance(exc, ast.Name) and exc.id == "NotImplementedError":
                continue
            if isinstance(exc, ast.Call) and isinstance(exc.func, ast.Name) and exc.func.id == "NotImplementedError":
                continue
        meaningful.append(st)
    return len(meaningful) == 0


def inspect_python_code_ast(code: Optional[str]) -> dict[str, Any]:
    """
    Phân tích cú pháp và cấu trúc tĩnh mã Python bằng `ast.parse` (an toàn tuyệt đối, không thực thi mã).
    Phát hiện sớm:
    - Lỗi cú pháp / thụt lề (`SyntaxError`, `IndentationError`) kèm số dòng
    - Mã rỗng hoặc chưa viết lời giải (chỉ giữ khung `pass`)
    - Lỗi OOP đặc trưng: phương thức trong `class` thiếu tham số `self`, hoặc viết nhầm `_init_`
    - Chế độ đọc dữ liệu `input()` / `sys.stdin`
    """
    src = (code or "").replace("\r\n", "\n")
    if not src.strip():
        return {
            "is_empty": True,
            "syntax_valid": True,
            "syntax_error_type": None,
            "syntax_error_line": None,
            "syntax_error_msg": None,
            "is_stub_only": True,
            "uses_stdin": False,
            "methods_missing_self": [],
            "misspelled_init": [],
            "imported_modules": [],
        }

    try:
        tree = ast.parse(src)
    except SyntaxError as exc:
        return {
            "is_empty": False,
            "syntax_valid": False,
            "syntax_error_type": type(exc).__name__,
            "syntax_error_line": exc.lineno,
            "syntax_error_msg": exc.msg,
            "is_stub_only": False,
            "uses_stdin": False,
            "methods_missing_self": [],
            "misspelled_init": [],
            "imported_modules": [],
        }

    uses_stdin = False
    methods_missing_self: list[str] = []
    misspelled_init: list[str] = []
    imported_modules: set[str] = set()
    callable_nodes: list[ast.FunctionDef | ast.AsyncFunctionDef] = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name:
                    imported_modules.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported_modules.add(node.module.split(".")[0])
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "input":
            uses_stdin = True
        elif isinstance(node, ast.Attribute) and node.attr in {"stdin", "readline", "readlines"}:
            uses_stdin = True
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            callable_nodes.append(node)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    if item.name in {"_init_", "__int__", "init"}:
                        misspelled_init.append(f"{node.name}.{item.name}")
                    decorator_names = {
                        d.id
                        for d in item.decorator_list
                        if isinstance(d, ast.Name)
                    }
                    if "staticmethod" not in decorator_names:
                        total_args = len(item.args.posonlyargs) + len(item.args.args)
                        if total_args == 0 and item.args.vararg is None:
                            methods_missing_self.append(f"{node.name}.{item.name}")

    top_non_defs = [
        st
        for st in tree.body
        if not isinstance(st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom))
    ]
    if callable_nodes and not top_non_defs:
        is_stub_only = all(_is_noop_body(fn.body) for fn in callable_nodes)
    else:
        is_stub_only = _is_noop_body(tree.body)

    return {
        "is_empty": False,
        "syntax_valid": True,
        "syntax_error_type": None,
        "syntax_error_line": None,
        "syntax_error_msg": None,
        "is_stub_only": is_stub_only,
        "uses_stdin": uses_stdin,
        "methods_missing_self": methods_missing_self,
        "misspelled_init": misspelled_init,
        "imported_modules": sorted(imported_modules),
    }


def classify_coding_error(
    ast_info: dict[str, Any],
    evaluated_cases: list[dict[str, Any]],
) -> tuple[Optional[str], str]:
    """
    Tự động phân loại bản chất lỗi thực thi vào các nhóm lỗi của SmartLearn
    (`syntax`, `logic`, `application`) kèm thông điệp chẩn đoán tiếng Việt rõ ràng.
    """
    total = len(evaluated_cases)
    passed = sum(1 for tc in evaluated_cases if tc["passed"])
    if total > 0 and passed == total:
        return None, "Xuất sắc! Mã nguồn đã vượt qua toàn bộ 100% Test Cases (bao gồm cả Test Cases ẩn)."

    # 1. Lỗi cú pháp / thụt lề / quên self / viết sai __init__
    if not ast_info["syntax_valid"]:
        err_name = ast_info["syntax_error_type"] or "SyntaxError"
        line_str = f" tại dòng {ast_info['syntax_error_line']}" if ast_info["syntax_error_line"] else ""
        return (
            "syntax",
            f"Phát hiện lỗi cú pháp Python ({err_name}{line_str}): {ast_info['syntax_error_msg']}.",
        )

    for tc in evaluated_cases:
        exc_type = tc.get("exception_type") or ""
        if exc_type in SYNTAX_EXCEPTION_NAMES:
            return (
                "syntax",
                f"Phát hiện lỗi cú pháp khi thực thi ({exc_type}): {tc.get('exception_message') or ''}.",
            )

    if ast_info["methods_missing_self"]:
        m_name = ast_info["methods_missing_self"][0]
        return (
            "syntax",
            f"Phương thức `{m_name}()` trong lớp thiếu tham số đầu tiên `self` theo quy tắc cú pháp OOP của Python.",
        )

    if ast_info["misspelled_init"]:
        m_name = ast_info["misspelled_init"][0]
        return (
            "syntax",
            f"Viết sai tên hàm khởi tạo `{m_name}` — trong Python phải dùng chính xác 2 dấu gạch dưới mỗi bên: `__init__`.",
        )

    # 2. Mã rỗng hoặc chưa cài đặt thân hàm (`pass`)
    if ast_info["is_empty"] or ast_info["is_stub_only"]:
        return (
            "application",
            "Mã nguồn đang để trống hoặc chỉ giữ khung `pass` mẫu, chưa triển khai thuật toán giải quyết bài toán.",
        )

    # 3. Quá thời gian thực thi (vòng lặp vô hạn / đệ quy không dừng) hoặc lỗi cận biên chỉ số
    for tc in evaluated_cases:
        if tc.get("timed_out"):
            return (
                "logic",
                "Quá giới hạn thời gian chạy (Timeout 3 giây) — kiểm tra lại điều kiện dừng vòng lặp `while` hoặc điểm neo đệ quy.",
            )
        exc_type = tc.get("exception_type") or ""
        exc_msg = tc.get("exception_message") or ""
        if exc_type in LOGIC_EXCEPTION_NAMES:
            return (
                "logic",
                f"Lỗi logic điều kiện biên / chỉ số ({exc_type}): {exc_msg}",
            )

    # 4. Ngoại lệ lắp ghép & vận dụng hàm/đối tượng (`NameError`, `AttributeError`, `TypeError`, ...)
    for tc in evaluated_cases:
        exc_type = tc.get("exception_type") or ""
        exc_msg = tc.get("exception_message") or ""
        if exc_type:
            if exc_type == "TypeError" and "positional argument" in exc_msg and "given" in exc_msg:
                return (
                    "application",
                    f"Sai chữ ký hàm / số lượng tham số truyền vào ({exc_type}): {exc_msg}",
                )
            return (
                "application",
                f"Lỗi vận dụng & lắp ghép cấu trúc mã nguồn ({exc_type}): {exc_msg}",
            )

    # 5. Chạy không văng ngoại lệ nhưng sai kết quả Test Cases -> Logic Error
    failed_count = total - passed
    return (
        "logic",
        (
            f"Mã nguồn chạy hoàn tất không văng ngoại lệ nhưng sai kết quả ở {failed_count}/{total} Test Cases "
            "(kiểm tra lại điều kiện rẽ nhánh, cận biên `range()` hoặc vị trí lệnh `return`)."
        ),
    )


def grade_coding_submission(
    db: Session,
    student_id: int,
    course_id: int,
    exercise: CodingExercise,
    submitted_code: str,
    execution_results: list[dict[str, Any]],
    record_attempt: bool = True,
) -> dict[str, Any]:
    """
    Chấm điểm bài nộp Thực hành Gõ Code dựa trên:
    - Kiểm tra cây cú pháp tĩnh `inspect_python_code_ast` ngay trên máy chủ
    - Đối chiếu `actual_output` từ Pyodide Worker với `CodingTestCase.expected_output` trong CSDL
    - Che giấu tuyệt đối `input_data`, `expected_output` và `actual_output` của các Test Case ẩn (`is_hidden=True`)
    - Cập nhật `r_p`, `f_p`, `eta_p`, `e_p` trong `student_item_states` và ghi nhận `assessment_attempts`.
    """
    ordered_cases = sorted(exercise.test_cases, key=lambda tc: (tc.order_index, tc.id))
    if not ordered_cases:
        raise ValueError("Bài tập code chưa được cấu hình Test Cases để chấm điểm.")

    ast_info = inspect_python_code_ast(submitted_code)
    required_sci_mods = detect_required_scientific_modules(
        exercise.starter_code,
        exercise.solution_code,
    )
    submitted_mods = set(ast_info.get("imported_modules") or [])
    missing_sci_mods = sorted(required_sci_mods - submitted_mods) if required_sci_mods else []
    results_by_id: dict[int, dict[str, Any]] = {}
    for item in execution_results or []:
        if isinstance(item, dict) and item.get("test_case_id") is not None:
            try:
                results_by_id[int(item["test_case_id"])] = item
            except (TypeError, ValueError):
                continue

    evaluated_cases: list[dict[str, Any]] = []
    public_case_reports: list[dict[str, Any]] = []
    passed_count = 0

    for idx, tc in enumerate(ordered_cases, start=1):
        if not ast_info["syntax_valid"]:
            timed_out = False
            exc_type = ast_info["syntax_error_type"] or "SyntaxError"
            exc_msg = f"Dòng {ast_info['syntax_error_line']}: {ast_info['syntax_error_msg']}"
            actual_norm = ""
            runtime_ms = 0
            is_passed = False
        else:
            raw_res = results_by_id.get(tc.id, {})
            timed_out = bool(raw_res.get("timed_out", False))
            exc_type = str(raw_res.get("exception_type") or "").strip() or None
            exc_msg = str(raw_res.get("exception_message") or "").strip() or None
            if timed_out and not exc_type:
                exc_type = "TimeoutError"
                exc_msg = f"Vượt quá thời gian giới hạn {exercise.time_limit_sec} giây."
            actual_norm = normalize_code_output(raw_res.get("actual_output", ""))
            expected_norm = normalize_code_output(tc.expected_output)
            runtime_ms = max(0, int(raw_res.get("runtime_ms") or 0))
            is_passed = (not timed_out) and (exc_type is None) and (actual_norm == expected_norm)

        if is_passed:
            passed_count += 1

        eval_record = {
            "test_case_id": tc.id,
            "index": idx,
            "is_hidden": tc.is_hidden,
            "passed": is_passed,
            "timed_out": timed_out,
            "exception_type": exc_type,
            "exception_message": exc_msg,
            "runtime_ms": runtime_ms,
        }
        evaluated_cases.append(eval_record)

        if tc.is_hidden:
            public_case_reports.append(
                {
                    "test_case_id": tc.id,
                    "index": idx,
                    "description": tc.description or f"Test Case ẩn #{idx}",
                    "is_hidden": True,
                    "passed": is_passed,
                    "timed_out": timed_out,
                    "exception_type": exc_type,
                    "exception_message": "Chi tiết đầu ra được ẩn trên Test Case kiểm tra biên." if exc_type else None,
                    "input_data": None,
                    "expected_output": None,
                    "actual_output": None,
                    "runtime_ms": runtime_ms,
                }
            )
        else:
            public_case_reports.append(
                {
                    "test_case_id": tc.id,
                    "index": idx,
                    "description": tc.description or f"Test Case mẫu #{idx}",
                    "is_hidden": False,
                    "passed": is_passed,
                    "timed_out": timed_out,
                    "exception_type": exc_type,
                    "exception_message": exc_msg,
                    "input_data": tc.input_data,
                    "expected_output": normalize_code_output(tc.expected_output),
                    "actual_output": actual_norm,
                    "runtime_ms": runtime_ms,
                }
            )

    total_cases = len(ordered_cases)
    current_pass_rate = round(passed_count / total_cases, 4)
    all_passed = passed_count == total_cases
    detected_error_type, diagnostic_message = classify_coding_error(ast_info, evaluated_cases)
    if missing_sci_mods and ast_info["syntax_valid"] and not ast_info["is_empty"] and not ast_info["is_stub_only"]:
        # Yêu cầu bài tập thư viện thật (NumPy/Pandas/scikit-learn) phải thực sự import thư viện đó
        all_passed = False
        passed_count = 0
        current_pass_rate = 0.0
        for rep in public_case_reports:
            rep["passed"] = False
        mods_str = ", ".join(missing_sci_mods)
        detected_error_type = "application"
        diagnostic_message = (
            f"Bài tập này yêu cầu sử dụng trực tiếp thư viện `{mods_str}` — "
            f"hãy `import {missing_sci_mods[0]}` và giải bằng API thật của thư viện thay vì mô phỏng bằng Python thuần."
        )

    state = (
        db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            StudentItemState.exercise_id == exercise.id,
        )
        .first()
    )

    attempt_id: Optional[int] = None
    if record_attempt:
        now = utcnow()
        if state is None:
            new_fail_count = 0 if all_passed else 1
            best_r = current_pass_rate
            eta_p = compute_coding_penalty_eta(new_fail_count)
            e_p = compute_coding_evidence(best_r, new_fail_count)
            state = StudentItemState(
                student_id=student_id,
                topic_id=exercise.topic_id,
                item_type="coding_exercise",
                question_id=None,
                exercise_id=exercise.id,
                last_is_correct=all_passed,
                fail_count=new_fail_count,
                attempt_count=1,
                best_pass_rate=best_r,
                effective_evidence=e_p,
                last_error_type=detected_error_type,
                last_submitted_answer=submitted_code,
                leitner_box=1,
                updated_at=now,
            )
            sync_item_state_leitner(state, is_correct=all_passed, is_new_state=True, now=now)
            db.add(state)
        else:
            state.attempt_count = (state.attempt_count or 0) + 1
            if not all_passed:
                state.fail_count = (state.fail_count or 0) + 1
                state.last_error_type = detected_error_type
            state.last_is_correct = all_passed
            state.best_pass_rate = round(max(float(state.best_pass_rate or 0.0), current_pass_rate), 4)
            state.effective_evidence = compute_coding_evidence(state.best_pass_rate, state.fail_count)
            sync_item_state_leitner(state, is_correct=all_passed, is_new_state=False, now=now)
            state.last_submitted_answer = submitted_code
            state.updated_at = now
            eta_p = compute_coding_penalty_eta(state.fail_count)

        attempt = AssessmentAttempt(
            student_id=student_id,
            course_id=course_id,
            topic_id=exercise.topic_id,
            mode="coding_lab",
            total_items=total_cases,
            correct_items=passed_count,
            score_percent=round(current_pass_rate * 100.0, 2),
            started_at=now,
            completed_at=now,
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)
        attempt_id = attempt.id
        best_r = state.best_pass_rate
        fail_count = state.fail_count
        attempt_count = state.attempt_count
        e_p = state.effective_evidence

        # Chặng 4: Tự động cập nhật M_code(t), C(t), M(t), truy vết lỗ hổng DAG và lưu MasterySnapshot
        from app.services.gap_detector import record_mastery_snapshots_for_topics

        snaps = record_mastery_snapshots_for_topics(
            db=db,
            student_id=student_id,
            target_topic_ids=[exercise.topic_id],
            attempt_id=attempt.id,
        )
        topic_snap = next((s for s in snaps if s.topic_id == exercise.topic_id), None)
        mastery_snapshot_summary = (
            {
                "snapshot_id": topic_snap.id,
                "theory_m": topic_snap.theory_m,
                "code_m": topic_snap.code_m,
                "confidence_c": topic_snap.confidence_c,
                "raw_m": topic_snap.raw_m,
                "effective_m": topic_snap.effective_m,
                "mastery_status": topic_snap.mastery_status,
                "gap_type": topic_snap.gap_type,
                "dominant_error_type": topic_snap.dominant_error_type,
            }
            if topic_snap is not None
            else None
        )
    else:
        prev_fail = state.fail_count if state else 0
        fail_count = prev_fail if all_passed else prev_fail + 1
        best_r = max(float(state.best_pass_rate if state else 0.0), current_pass_rate)
        eta_p = compute_coding_penalty_eta(fail_count)
        e_p = compute_coding_evidence(best_r, fail_count)
        attempt_count = (state.attempt_count if state else 0) + 1
        mastery_snapshot_summary = None

    return {
        "attempt_id": attempt_id,
        "exercise_id": exercise.id,
        "all_passed": all_passed,
        "passed_count": passed_count,
        "total_count": total_cases,
        "current_pass_rate": current_pass_rate,
        "score_percent": round(current_pass_rate * 100.0, 2),
        "best_pass_rate": best_r,
        "fail_count": fail_count,
        "attempt_count": attempt_count,
        "penalty_eta": eta_p,
        "effective_evidence": e_p,
        "leitner_box": state.leitner_box if (record_attempt and state) else 1,
        "next_review_at": (
            state.next_review_at.isoformat() if (record_attempt and state and state.next_review_at) else None
        ),
        "detected_error_type": detected_error_type,
        "detected_error_short": ERROR_TYPE_SHORT_LABELS.get(detected_error_type) if detected_error_type else None,
        "detected_error_label": ERROR_TYPE_LABELS.get(detected_error_type) if detected_error_type else None,
        "diagnostic_message": diagnostic_message,
        "test_results": public_case_reports,
        "mastery_snapshot": mastery_snapshot_summary,
    }


# ---------------------------------------------------------------------------
# Bộ mô phỏng Pyodide Worker dùng riêng cho kiểm thử tự động `pytest`
# (KHÔNG gọi từ HTTP endpoint công khai để đảm bảo cô lập bảo mật máy chủ).
# ---------------------------------------------------------------------------
_LOCAL_WORKER_RUNNER_SCRIPT = r"""
import ast
import io
import json
import sys
import time

payload = json.loads(sys.stdin.read())
student_code = payload["code"]
tc_input = payload["input_data"]

uses_stdin = False
try:
    tree = ast.parse(student_code)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "input":
            uses_stdin = True
        elif isinstance(node, ast.Attribute) and node.attr in {"stdin", "readline", "readlines"}:
            uses_stdin = True
except SyntaxError as exc:
    print(json.dumps({
        "actual_output": "",
        "exception_type": type(exc).__name__,
        "exception_message": f"Dòng {exc.lineno}: {exc.msg}",
        "runtime_ms": 0,
    }))
    raise SystemExit(0)

t0 = time.perf_counter()
stdout_buf = io.StringIO()
orig_stdout = sys.stdout
orig_stdin = sys.stdin
ns = {"__name__": "__main__"}

try:
    sys.stdout = stdout_buf
    if uses_stdin:
        sys.stdin = io.StringIO(tc_input + ("\n" if not tc_input.endswith("\n") else ""))
        exec(compile(student_code, "<student_code>", "exec"), ns)
    else:
        sys.stdin = io.StringIO("")
        exec(compile(student_code, "<student_code>", "exec"), ns)
        if tc_input.strip():
            stdout_buf.seek(0)
            stdout_buf.truncate(0)
            exec(compile(tc_input, "<test_case>", "exec"), ns)
    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    sys.stdout = orig_stdout
    print(json.dumps({
        "actual_output": stdout_buf.getvalue(),
        "exception_type": None,
        "exception_message": None,
        "runtime_ms": elapsed_ms,
    }))
except BaseException as exc:
    elapsed_ms = int((time.perf_counter() - t0) * 1000)
    sys.stdout = orig_stdout
    exc_name = "RuntimeError" if isinstance(exc, SystemExit) else type(exc).__name__
    print(json.dumps({
        "actual_output": stdout_buf.getvalue(),
        "exception_type": exc_name,
        "exception_message": str(exc),
        "runtime_ms": elapsed_ms,
    }))
finally:
    sys.stdin = orig_stdin
    sys.stdout = orig_stdout
"""


def simulate_worker_execution(
    code: str,
    test_cases: list[CodingTestCase],
    time_limit_sec: float = 3.0,
) -> list[dict[str, Any]]:
    """
    Mô phỏng chính xác cơ chế chạy từng Test Case cô lập có timeout của `pyodide_worker.js`
    để phục vụ kiểm thử tự động `pytest` và xác minh lời giải mẫu `sample_curriculum.json` / lộ trình AI.
    Hỗ trợ tự động cấp thêm thời gian nạp tiến trình khi bài tập sử dụng NumPy / Pandas / scikit-learn.
    """
    results: list[dict[str, Any]] = []
    code_mods = detect_imported_modules(code)
    for tc in sorted(test_cases, key=lambda x: (x.order_index, x.id)):
        tc_mods = code_mods | detect_imported_modules(tc.input_data)
        uses_heavy_sci = bool(tc_mods & SCIENTIFIC_IMPORT_MODULES)
        effective_timeout = max(float(time_limit_sec), 20.0) if uses_heavy_sci else float(time_limit_sec)
        payload = json.dumps({"code": code, "input_data": tc.input_data})
        try:
            proc = subprocess.run(
                [sys.executable, "-I", "-c", _LOCAL_WORKER_RUNNER_SCRIPT],
                input=payload,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=effective_timeout,
            )
            parsed = json.loads(proc.stdout.strip().splitlines()[-1])
            results.append(
                {
                    "test_case_id": tc.id,
                    "actual_output": parsed.get("actual_output", ""),
                    "exception_type": parsed.get("exception_type"),
                    "exception_message": parsed.get("exception_message"),
                    "timed_out": False,
                    "runtime_ms": parsed.get("runtime_ms", 0),
                }
            )
        except subprocess.TimeoutExpired:
            results.append(
                {
                    "test_case_id": tc.id,
                    "actual_output": "",
                    "exception_type": "TimeoutError",
                    "exception_message": f"Quá thời gian giới hạn {time_limit_sec} giây.",
                    "timed_out": True,
                    "runtime_ms": int(time_limit_sec * 1000),
                }
            )
        except Exception as exc:
            results.append(
                {
                    "test_case_id": tc.id,
                    "actual_output": "",
                    "exception_type": type(exc).__name__,
                    "exception_message": str(exc),
                    "timed_out": False,
                    "runtime_ms": 0,
                }
            )
    return results
