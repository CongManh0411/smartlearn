"""
Phân hệ Chấm điểm Trắc nghiệm 4 dạng & Phân loại 5 Nhóm Lỗi sai Lập trình (Chặng 3).

Hỗ trợ:
- 4 dạng câu hỏi: `concept_mcq`, `code_tracing`, `find_bug`, `fill_in_code`
- Gắn nhãn & chẩn đoán lỗi sai 2 cấp:
  (1) `distractor_error_type` trên từng phương án nhiễu mà sinh viên chọn
  (2) `primary_error_type` của câu hỏi (fallback khi bỏ trống hoặc câu điền code)
- Chống tăng điểm ảo do học vẹt câu cũ bằng công thức bằng chứng hiệu dụng e_q:
    e_q = 0                                   nếu c_{q,last} = 0
    e_q = 1.0                                 nếu c_{q,last} = 1 và f_q = 0
    e_q = max(0.50, 1 / (1 + 0.35 * f_q))     nếu c_{q,last} = 1 và f_q >= 1
- Lưu trạng thái độc nhất vào `student_item_states` và lịch sử phiên `assessment_attempts`.
"""

from __future__ import annotations

import ast
import re
from typing import Any, Optional

from sqlalchemy.orm import Session

from app.models import (
    AssessmentAttempt,
    ERROR_TYPES,
    Question,
    StudentItemState,
    utcnow,
)
from app.services.leitner_service import sync_item_state_leitner

QUESTION_TYPE_LABELS: dict[str, str] = {
    "concept_mcq": "Concept MCQ (Khái niệm)",
    "code_tracing": "Code Tracing (Đoán Output)",
    "find_bug": "Find Bug (Tìm dòng lỗi)",
    "fill_in_code": "Fill-in-the-Code (Điền mã)",
}

SKILL_DIMENSION_LABELS: dict[str, str] = {
    "theory": "Lý thuyết & Đọc hiểu (M_th)",
    "code": "Thực hành & Vận dụng (M_code)",
}

ERROR_TYPE_LABELS: dict[str, str] = {
    "concept": "Concept Error – Hiểu sai bản chất khái niệm",
    "syntax": "Syntax Error – Sai quy tắc cú pháp / từ khóa",
    "logic": "Logic Error – Sai điều kiện / cận biên / vị trí return",
    "code_tracing": "Code Tracing Error – Theo dõi sai trạng thái biến / luồng chạy",
    "application": "Application Error – Lắp ghép sai cấu trúc giải bài toán",
}

ERROR_TYPE_SHORT_LABELS: dict[str, str] = {
    "concept": "Concept Error",
    "syntax": "Syntax Error",
    "logic": "Logic Error",
    "code_tracing": "Code Tracing Error",
    "application": "Application Error",
}

DIFFICULTY_LABELS: dict[int, str] = {
    1: "Nhận biết (w=1)",
    2: "Thông hiểu (w=2)",
    3: "Vận dụng (w=3)",
}


def compute_question_evidence(is_correct: bool, fail_count: int) -> float:
    """
    Tính điểm bằng chứng hiệu dụng e_q theo Công thức (3) mục 7.1:
    - Trả lời sai ở lần gần nhất (c_{q,last} = 0) -> e_q = 0.0
    - Trả lời đúng ngay từ lần đầu (c_{q,last} = 1, f_q = 0) -> e_q = 1.0
    - Từng làm sai f_q >= 1 lần rồi làm lại đúng -> e_q = max(0.50, 1 / (1 + 0.35 * f_q))
      (Với f_q = 1 => e_q ≈ 0.7407 < 0.75, ngăn học vẹt câu cũ đạt ngưỡng Mastered 75%).
    """
    if not is_correct:
        return 0.0
    if fail_count <= 0:
        return 1.0
    discounted = 1.0 / (1.0 + 0.35 * fail_count)
    return round(max(0.50, discounted), 4)


def normalize_options(options_json: Any) -> list[dict[str, Optional[str]]]:
    """Chuẩn hóa options_json từ CSDL về danh sách chuẩn [{'key', 'text', 'distractor_error_type'}]."""
    if not options_json:
        return []
    normalized: list[dict[str, Optional[str]]] = []
    if isinstance(options_json, list):
        for idx, item in enumerate(options_json):
            if isinstance(item, dict):
                key = str(item.get("key") or chr(65 + idx)).strip().upper()
                text = str(item.get("text") or "").strip()
                err = item.get("distractor_error_type")
                err_clean = str(err).strip() if err in ERROR_TYPES else None
                if key and text:
                    normalized.append(
                        {
                            "key": key,
                            "text": text,
                            "distractor_error_type": err_clean,
                        }
                    )
    elif isinstance(options_json, dict):
        for key, val in options_json.items():
            key_clean = str(key).strip().upper()
            if isinstance(val, dict):
                text = str(val.get("text") or "").strip()
                err = val.get("distractor_error_type")
                err_clean = str(err).strip() if err in ERROR_TYPES else None
            else:
                text = str(val).strip()
                err_clean = None
            if key_clean and text:
                normalized.append(
                    {
                        "key": key_clean,
                        "text": text,
                        "distractor_error_type": err_clean,
                    }
                )
    return normalized


def _ast_equivalent_python_fragment(submitted: str, expected: str) -> bool:
    """
    So sánh tương đương cú pháp AST an toàn (KHÔNG thực thi mã) cho dạng `fill_in_code`.
    Giúp chấp nhận các cách viết tương đương hợp lệ trong Python như:
    - `score >= 5.0` và `score>=5.0` (nhưng KHÔNG chấp nhận `score > 5.0`)
    - `'PASS'` và `"PASS"`
    - `def __init__(self, x):` và `def __init__(self,x):`
    """
    sub = submitted.strip()
    exp = expected.strip()
    if not sub or not exp:
        return False

    # Trường hợp 1: Biểu thức Python đơn lẻ (mode='eval')
    try:
        sub_tree = ast.parse(sub, mode="eval")
        exp_tree = ast.parse(exp, mode="eval")
        return ast.dump(sub_tree, include_attributes=False) == ast.dump(
            exp_tree, include_attributes=False
        )
    except SyntaxError:
        pass

    # Trường hợp 2: Câu lệnh đơn (VD: `self.x = x`, `return total`)
    try:
        sub_exec = ast.parse(sub, mode="exec")
        exp_exec = ast.parse(exp, mode="exec")
        return ast.dump(sub_exec, include_attributes=False) == ast.dump(
            exp_exec, include_attributes=False
        )
    except SyntaxError:
        pass

    # Trường hợp 3: Dòng tiêu đề khối lệnh kết thúc bằng dấu `:` (VD: `elif score >= 5.0:`)
    if sub.endswith(":") and exp.endswith(":"):
        try:
            sub_hdr = ast.parse(f"{sub}\n    pass", mode="exec")
            exp_hdr = ast.parse(f"{exp}\n    pass", mode="exec")
            return ast.dump(sub_hdr, include_attributes=False) == ast.dump(
                exp_hdr, include_attributes=False
            )
        except SyntaxError:
            pass

    return False


def matches_fill_in_answer(submitted: str, correct_answer: str) -> bool:
    """
    Đối chiếu đáp án điền khuyết (hỗ trợ nhiều biến thể đúng phân tách bởi `||`).
    """
    sub_clean = submitted.replace("\r\n", "\n").strip()
    if not sub_clean:
        return False

    variants = [v.strip() for v in correct_answer.split("||") if v.strip()]
    if not variants:
        variants = [correct_answer.strip()]

    for expected in variants:
        if sub_clean == expected:
            return True
        # Chuẩn hóa khoảng trắng thừa giữa các từ đơn giản nhưng giữ nguyên phân biệt hoa/thường
        if re.sub(r"\s+", " ", sub_clean) == re.sub(r"\s+", " ", expected):
            if _ast_equivalent_python_fragment(sub_clean, expected):
                return True
        if _ast_equivalent_python_fragment(sub_clean, expected):
            return True
    return False


def grade_single_question(question: Question, submitted_answer: Optional[str]) -> dict[str, Any]:
    """
    Chấm điểm một câu hỏi đơn lẻ thuộc bất kỳ dạng nào trong 4 dạng (`QUESTION_TYPES`)
    và xác định chính xác nhóm lỗi sai ở 2 cấp.
    """
    raw_answer = (submitted_answer or "").strip()
    is_blank = raw_answer == ""
    options = normalize_options(question.options_json)
    primary_err = question.primary_error_type if question.primary_error_type in ERROR_TYPES else "concept"

    if options and question.question_type != "fill_in_code":
        expected_key = question.correct_answer.strip().upper()
        submitted_key = raw_answer.upper()
        is_correct = (not is_blank) and (submitted_key == expected_key)

        selected_option = next((opt for opt in options if opt["key"] == submitted_key), None)
        correct_option = next((opt for opt in options if opt["key"] == expected_key), None)

        if is_correct:
            detected_error_type = None
            error_source = None
        else:
            distractor_err = selected_option.get("distractor_error_type") if selected_option else None
            if distractor_err in ERROR_TYPES:
                detected_error_type = distractor_err
                error_source = "distractor"
            else:
                detected_error_type = primary_err
                error_source = "question_primary"

        return {
            "question_id": question.id,
            "question_type": question.question_type,
            "skill_dimension": question.skill_dimension,
            "difficulty_weight": question.difficulty_weight,
            "submitted_answer": submitted_key if selected_option else raw_answer,
            "selected_option_text": selected_option["text"] if selected_option else None,
            "correct_answer": expected_key,
            "correct_option_text": correct_option["text"] if correct_option else None,
            "is_blank": is_blank,
            "is_correct": is_correct,
            "detected_error_type": detected_error_type,
            "detected_error_label": ERROR_TYPE_LABELS.get(detected_error_type) if detected_error_type else None,
            "error_source": error_source,
            "explanation_md": question.explanation_md or "",
        }

    # Dạng điền code (`fill_in_code`) hoặc câu tự điền Output / Dòng lỗi không có phương án A/B/C/D
    if options and question.question_type == "fill_in_code":
        # Trường hợp câu fill_in_code được cấu hình kèm các phương án chọn
        expected_key = question.correct_answer.strip().upper()
        submitted_key = raw_answer.upper()
        selected_option = next((opt for opt in options if opt["key"] == submitted_key), None)
        correct_option = next((opt for opt in options if opt["key"] == expected_key), None)
        if selected_option is not None and correct_option is not None:
            is_correct = submitted_key == expected_key
        else:
            is_correct = matches_fill_in_answer(raw_answer, question.correct_answer)
        if is_correct:
            detected_error_type = None
            error_source = None
        else:
            distractor_err = selected_option.get("distractor_error_type") if selected_option else None
            detected_error_type = distractor_err if distractor_err in ERROR_TYPES else primary_err
            error_source = "distractor" if distractor_err in ERROR_TYPES else "question_primary"
        return {
            "question_id": question.id,
            "question_type": question.question_type,
            "skill_dimension": question.skill_dimension,
            "difficulty_weight": question.difficulty_weight,
            "submitted_answer": raw_answer,
            "selected_option_text": selected_option["text"] if selected_option else None,
            "correct_answer": question.correct_answer.split("||")[0].strip(),
            "correct_option_text": correct_option["text"] if correct_option else None,
            "is_blank": is_blank,
            "is_correct": is_correct,
            "detected_error_type": detected_error_type,
            "detected_error_label": ERROR_TYPE_LABELS.get(detected_error_type) if detected_error_type else None,
            "error_source": error_source,
            "explanation_md": question.explanation_md or "",
        }

    is_correct = matches_fill_in_answer(raw_answer, question.correct_answer)
    detected_error_type = None if is_correct else primary_err
    error_source = None if is_correct else "question_primary"
    canonical_correct = question.correct_answer.split("||")[0].strip()

    return {
        "question_id": question.id,
        "question_type": question.question_type,
        "skill_dimension": question.skill_dimension,
        "difficulty_weight": question.difficulty_weight,
        "submitted_answer": raw_answer,
        "selected_option_text": None,
        "correct_answer": canonical_correct,
        "correct_option_text": None,
        "is_blank": is_blank,
        "is_correct": is_correct,
        "detected_error_type": detected_error_type,
        "detected_error_label": ERROR_TYPE_LABELS.get(detected_error_type) if detected_error_type else None,
        "error_source": error_source,
        "explanation_md": question.explanation_md or "",
    }


def submit_quiz_attempt(
    db: Session,
    student_id: int,
    course_id: int,
    questions: list[Question],
    answers_by_qid: dict[int, Optional[str]],
    topic_id: Optional[int] = None,
    mode: str = "topic_quiz",
) -> dict[str, Any]:
    """
    Chấm toàn bộ một phiên làm bài trắc nghiệm:
    1. Chấm từng câu & gắn nhãn 5 nhóm lỗi sai.
    2. Cập nhật bằng chứng độc nhất `e_q`, số lần sai `f_q` và hộp Leitner trong `student_item_states`.
    3. Lưu phiên làm bài vào `assessment_attempts`.
    """
    if not questions:
        raise ValueError("Danh sách câu hỏi chấm điểm không được rỗng.")

    q_ids = [q.id for q in questions]
    existing_states = {
        st.question_id: st
        for st in db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            StudentItemState.question_id.in_(q_ids),
        )
        .all()
        if st.question_id is not None
    }

    now = utcnow()
    item_results: list[dict[str, Any]] = []
    error_counts: dict[str, int] = {err: 0 for err in ERROR_TYPES}
    skill_stats: dict[str, dict[str, float]] = {
        "theory": {"total": 0, "correct": 0, "weight_sum": 0.0, "evidence_weighted_sum": 0.0},
        "code": {"total": 0, "correct": 0, "weight_sum": 0.0, "evidence_weighted_sum": 0.0},
    }

    correct_count = 0
    total_weight = 0
    correct_weight = 0
    effective_weight_sum = 0.0

    for q in questions:
        submitted_raw = answers_by_qid.get(q.id)
        graded = grade_single_question(q, submitted_raw)
        is_correct = graded["is_correct"]
        detected_err = graded["detected_error_type"]
        weight = max(1, int(q.difficulty_weight or 1))

        state = existing_states.get(q.id)
        was_previously_seen = state is not None
        prev_fail_count = state.fail_count if state is not None else 0

        if state is None:
            new_fail_count = 0 if is_correct else 1
            new_e_q = compute_question_evidence(is_correct=is_correct, fail_count=new_fail_count)
            state = StudentItemState(
                student_id=student_id,
                topic_id=q.topic_id,
                item_type="question",
                question_id=q.id,
                exercise_id=None,
                last_is_correct=is_correct,
                fail_count=new_fail_count,
                attempt_count=1,
                best_pass_rate=1.0 if is_correct else 0.0,
                effective_evidence=new_e_q,
                last_error_type=detected_err,
                last_submitted_answer=graded["submitted_answer"],
                leitner_box=1,
                updated_at=now,
            )
            sync_item_state_leitner(state, is_correct=is_correct, is_new_state=True, now=now)
            db.add(state)
            existing_states[q.id] = state
        else:
            state.attempt_count = (state.attempt_count or 0) + 1
            if not is_correct:
                state.fail_count = (state.fail_count or 0) + 1
                state.last_error_type = detected_err
            else:
                state.best_pass_rate = 1.0
            state.last_is_correct = is_correct
            state.effective_evidence = compute_question_evidence(
                is_correct=is_correct, fail_count=state.fail_count
            )
            sync_item_state_leitner(state, is_correct=is_correct, is_new_state=False, now=now)
            state.last_submitted_answer = graded["submitted_answer"]
            state.updated_at = now

        total_weight += weight
        if is_correct:
            correct_count += 1
            correct_weight += weight
        elif detected_err in error_counts:
            error_counts[detected_err] += 1

        effective_weight_sum += weight * state.effective_evidence

        dim = q.skill_dimension if q.skill_dimension in skill_stats else "theory"
        skill_stats[dim]["total"] += 1
        if is_correct:
            skill_stats[dim]["correct"] += 1
        skill_stats[dim]["weight_sum"] += weight
        skill_stats[dim]["evidence_weighted_sum"] += weight * state.effective_evidence

        graded.update(
            {
                "was_repeat_attempt": was_previously_seen,
                "previous_fail_count": prev_fail_count,
                "fail_count": state.fail_count,
                "attempt_count": state.attempt_count,
                "effective_evidence": state.effective_evidence,
                "is_discounted": bool(is_correct and state.fail_count > 0),
                "leitner_box": state.leitner_box,
                "next_review_at": state.next_review_at.isoformat() if state.next_review_at else None,
            }
        )
        item_results.append(graded)

    total_items = len(questions)
    raw_score_percent = round((correct_count / total_items) * 100.0, 2)
    weighted_score_percent = round((correct_weight / total_weight) * 100.0, 2) if total_weight > 0 else 0.0
    effective_evidence_percent = (
        round((effective_weight_sum / total_weight) * 100.0, 2) if total_weight > 0 else 0.0
    )

    attempt = AssessmentAttempt(
        student_id=student_id,
        course_id=course_id,
        topic_id=topic_id,
        mode=mode,
        total_items=total_items,
        correct_items=correct_count,
        score_percent=weighted_score_percent,
        started_at=now,
        completed_at=now,
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    # Chặng 4: Tự động cập nhật năng lực kép (M_th, M_code, C, M), truy vết lỗ hổng DAG và lưu MasterySnapshot
    from app.services.gap_detector import record_mastery_snapshots_for_topics

    touched_topic_ids = list(dict.fromkeys(q.topic_id for q in questions if q.topic_id is not None))
    recorded_snapshots = record_mastery_snapshots_for_topics(
        db=db,
        student_id=student_id,
        target_topic_ids=touched_topic_ids,
        attempt_id=attempt.id,
    )

    non_zero_errors = {k: v for k, v in error_counts.items() if v > 0}
    dominant_error_type: Optional[str] = None
    if non_zero_errors:
        dominant_error_type = max(non_zero_errors.items(), key=lambda kv: kv[1])[0]

    skill_summary = {}
    for dim, st in skill_stats.items():
        w_sum = st["weight_sum"]
        skill_summary[dim] = {
            "total": int(st["total"]),
            "correct": int(st["correct"]),
            "evidence_percent": round((st["evidence_weighted_sum"] / w_sum) * 100.0, 2) if w_sum > 0 else None,
        }

    return {
        "attempt_id": attempt.id,
        "mode": mode,
        "total_items": total_items,
        "correct_items": correct_count,
        "raw_score_percent": raw_score_percent,
        "weighted_score_percent": weighted_score_percent,
        "effective_evidence_percent": effective_evidence_percent,
        "error_counts": error_counts,
        "dominant_error_type": dominant_error_type,
        "dominant_error_label": ERROR_TYPE_LABELS.get(dominant_error_type) if dominant_error_type else None,
        "skill_summary": skill_summary,
        "item_results": item_results,
        "snapshots_recorded": len(recorded_snapshots),
    }
