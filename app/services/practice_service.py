"""
Dịch vụ Re-assessment (Ưu tiên Câu hỏi & Bài code mới), Smart Practice (Luyện tập nhắm Nhóm lỗi sai)
và Sổ tay Lỗi sai (Error Notebook tổng hợp cả Trắc nghiệm & Bài tập Gõ Code) – Chặng 5.

Bám sát Mục 5.3, Mục 5.6 & Mục 7.5 Đề xuất Đề tài SmartLearn:
1. Re-assessment (`mode="reassessment"`):
   - Lọc ưu tiên tuyệt đối câu hỏi chưa có trong `student_item_states` của sinh viên, cân đối Lý thuyết + Code
     (mặc định ma trận 2 Lý thuyết + 4 Code = 6 câu, tự bù giữa hai trục nếu một trục thiếu câu mới).
   - Chỉ fallback sang câu hỏi cũ khi ngân hàng câu chưa gặp của chủ đề đã cạn, kèm cờ `bank_exhausted=True`
     và cảnh báo rõ ràng cho sinh viên / giảng viên.
   - Đề xuất kèm danh sách bài tập Gõ Code chưa từng làm (nếu có).
2. Smart Practice (`mode="smart_practice"`):
   - Tự động xác định nhóm lỗi sai chiếm ưu thế `dominant_error_type` (hoặc nhận nhóm lỗi chỉ định từ sinh viên).
   - Rút gói câu hỏi nhắm đúng nhóm lỗi đang yếu (ưu tiên câu từng sai thuộc nhóm lỗi đó → câu chưa gặp thuộc nhóm lỗi
     → câu còn lại thuộc nhóm lỗi), kèm danh sách bài tập Gõ Code cùng nhóm lỗi / từng sai.
3. Sổ tay Lỗi sai (Error Notebook):
   - Tổng hợp toàn bộ mục từng sai từ `student_item_states`:
     + Câu trắc nghiệm từng sai (`fail_count > 0` hoặc `last_is_correct == False`)
     + Bài tập gõ code từng lỗi (kèm mã nguồn nộp gần nhất `last_submitted_answer`, tỷ lệ pass `best_pass_rate`,
       nhóm lỗi 5 loại, số lần sai `f_p`, hộp Leitner 1–4 tương ứng 1–3–7–14 ngày, nút nhảy thẳng sang sửa code).
   - Hỗ trợ lọc theo khóa học (`course_id`), nhóm lỗi 5 loại (`error_type`) và loại mục (`item_type`).
"""

from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models import (
    CodingExercise,
    Course,
    ERROR_TYPES,
    Question,
    StudentItemState,
    Topic,
    utcnow,
)
from app.services.gap_detector import analyze_student_course_gaps
from app.services.leitner_service import (
    LEITNER_BOXES,
    LEITNER_BOX_BADGES,
    LEITNER_BOX_LABELS,
    LEITNER_INTERVAL_DAYS,
    clamp_leitner_box,
    is_leitner_due,
)
from app.services.mastery_engine import compute_student_topic_mastery
from app.services.quiz_grader import (
    DIFFICULTY_LABELS,
    ERROR_TYPE_LABELS,
    ERROR_TYPE_SHORT_LABELS,
    QUESTION_TYPE_LABELS,
    normalize_options,
    submit_quiz_attempt,
)
from app.services.recommendation_engine import generate_course_recommendations

REASSESSMENT_THEORY_QUOTA = 2
REASSESSMENT_CODE_QUOTA = 4
SMART_PRACTICE_DEFAULT_COUNT = 6


def _question_matches_error_type(
    question: Question,
    target_error_type: str,
    state: Optional[StudentItemState] = None,
) -> bool:
    """Kiểm tra câu hỏi có liên quan trực tiếp tới `target_error_type` (cấp câu hỏi, lịch sử sai, hoặc phương án nhiễu)."""
    if question.primary_error_type == target_error_type:
        return True
    if state is not None and state.last_error_type == target_error_type:
        return True
    for opt in normalize_options(question.options_json):
        if opt.get("distractor_error_type") == target_error_type:
            return True
    return False


# ---------------------------------------------------------------------------
# 1. RE-ASSESSMENT (Ưu tiên tuyệt đối câu hỏi & bài code mới chưa gặp)
# ---------------------------------------------------------------------------
def build_reassessment_package(
    db: Session,
    student_id: int,
    topic_id: int,
    theory_quota: int = REASSESSMENT_THEORY_QUOTA,
    code_quota: int = REASSESSMENT_CODE_QUOTA,
) -> dict[str, Any]:
    """
    Xây dựng gói Re-assessment cho 1 chủ đề:
    - Lọc tuyệt đối các câu hỏi CHƯA có trong `student_item_states` của sinh viên trước.
    - Cân đối Lý thuyết (mặc định 2) + Code (mặc định 4). Nếu một trục thiếu câu mới, bù từ trục còn lại
      của tập câu mới trước khi chạm vào câu cũ.
    - CHỈ fallback câu cũ khi ngân hàng câu mới đã cạn hoàn toàn hoặc không đủ `target_total`,
      và sinh cảnh báo rõ ràng cho sinh viên & giảng viên.
    """
    all_questions = (
        db.query(Question)
        .filter(Question.topic_id == topic_id)
        .order_by(Question.difficulty_weight.asc(), Question.id.asc())
        .all()
    )
    all_exercises = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic_id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    )

    states = (
        db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            StudentItemState.topic_id == topic_id,
        )
        .all()
    )
    seen_q_states: dict[int, StudentItemState] = {
        st.question_id: st for st in states if st.item_type == "question" and st.question_id is not None
    }
    seen_ex_states: dict[int, StudentItemState] = {
        st.exercise_id: st for st in states if st.item_type == "coding_exercise" and st.exercise_id is not None
    }

    target_total = max(1, int(theory_quota) + int(code_quota))
    unseen_questions = [q for q in all_questions if q.id not in seen_q_states]
    seen_questions = [q for q in all_questions if q.id in seen_q_states]

    # Tách tập câu mới thành 2 trục Lý thuyết & Code
    unseen_theory = [q for q in unseen_questions if q.skill_dimension != "code"]
    unseen_code = [q for q in unseen_questions if q.skill_dimension == "code"]

    selected_unseen: list[Question] = []
    pick_th = unseen_theory[:theory_quota]
    pick_cd = unseen_code[:code_quota]
    selected_unseen.extend(pick_th)
    selected_unseen.extend(pick_cd)

    # Nếu tổng câu mới chọn được chưa đủ target_total, lấy thêm từ phần câu mới còn dư ở cả 2 trục
    if len(selected_unseen) < target_total:
        chosen_ids = {q.id for q in selected_unseen}
        remaining_unseen = [q for q in unseen_questions if q.id not in chosen_ids]
        need = target_total - len(selected_unseen)
        selected_unseen.extend(remaining_unseen[:need])

    selected_fallback: list[Question] = []
    bank_exhausted = len(unseen_questions) == 0
    partial_fallback = False

    # Chỉ fallback sang câu cũ khi ngân hàng câu mới KHÔNG ĐỦ (cạn hoàn toàn hoặc ít hơn target_total khi có câu cũ)
    if len(selected_unseen) == 0 and seen_questions:
        # Ưu tiên câu cũ đang sai hoặc có bằng chứng thấp nhất / lâu chưa làm
        ordered_seen = sorted(
            seen_questions,
            key=lambda q: (
                0 if not seen_q_states[q.id].last_is_correct else 1,
                float(seen_q_states[q.id].effective_evidence or 0.0),
                -(seen_q_states[q.id].fail_count or 0),
                q.id,
            ),
        )
        selected_fallback = ordered_seen[:target_total]
    elif 0 < len(selected_unseen) < min(target_total, len(all_questions)):
        # Vẫn có câu mới: ưu tiên TUYỆT ĐỐI chỉ giao câu mới nếu có >= 1 câu mới (không trộn câu cũ gây nhiễu Re-assessment)
        # Chỉ báo lưu ý rằng ngân hàng câu mới còn ít hơn ma trận chuẩn.
        partial_fallback = False

    selected_questions = selected_unseen + selected_fallback

    unseen_exercises = [ex for ex in all_exercises if ex.id not in seen_ex_states]
    fallback_exercises = [ex for ex in all_exercises if ex.id in seen_ex_states]
    exercises_exhausted = len(all_exercises) > 0 and len(unseen_exercises) == 0

    warning_message: Optional[str] = None
    if bank_exhausted and selected_fallback:
        warning_message = (
            f"Ngân hàng câu hỏi mới của chủ đề này đã cạn (bạn đã gặp toàn bộ {len(all_questions)}/{len(all_questions)} câu). "
            f"Hệ thống tạm thời rút {len(selected_fallback)} câu cũ ưu tiên các câu còn yếu để ôn tập; "
            f"Giảng viên nên bổ sung thêm câu hỏi mới để Re-assessment đạt hiệu quả cao nhất."
        )
    elif len(unseen_questions) < target_total and len(all_questions) > 0 and len(unseen_questions) > 0:
        warning_message = (
            f"Chủ đề hiện chỉ còn {len(unseen_questions)} câu hỏi mới chưa gặp (ít hơn chuẩn {target_total} câu). "
            f"Hệ thống ưu tiên tuyệt đối chỉ đưa các câu mới này vào phiên Re-assessment."
        )

    if exercises_exhausted and warning_message is None:
        warning_message = (
            f"Bạn đã thử toàn bộ {len(all_exercises)}/{len(all_exercises)} bài tập gõ code của chủ đề này. "
            f"Giảng viên có thể bổ sung thêm bài tập code mới để đánh giá lại kỹ năng viết code."
        )

    return {
        "mode": "reassessment",
        "questions": selected_questions,
        "unseen_question_ids": {q.id for q in selected_unseen},
        "fallback_question_ids": {q.id for q in selected_fallback},
        "unseen_question_count": len(selected_unseen),
        "fallback_question_count": len(selected_fallback),
        "total_bank_questions": len(all_questions),
        "bank_exhausted": bank_exhausted,
        "partial_fallback": partial_fallback,
        "unseen_exercises": unseen_exercises,
        "fallback_exercises": fallback_exercises,
        "exercises_exhausted": exercises_exhausted,
        "theory_count": sum(1 for q in selected_questions if q.skill_dimension != "code"),
        "code_count": sum(1 for q in selected_questions if q.skill_dimension == "code"),
        "warning_message": warning_message,
    }


def submit_reassessment_attempt(
    db: Session,
    student_id: int,
    course_id: int,
    topic_id: int,
    answers_by_qid: dict[int, Optional[str]],
    selected_question_ids: Optional[list[int]] = None,
) -> dict[str, Any]:
    """Chấm bài Re-assessment (`mode='reassessment'`), cập nhật Mastery + DAG Gap + Top-3 Recommendations."""
    if selected_question_ids:
        q_map = {
            q.id: q
            for q in db.query(Question)
            .filter(Question.topic_id == topic_id, Question.id.in_(selected_question_ids))
            .all()
        }
        questions = [q_map[qid] for qid in selected_question_ids if qid in q_map]
    else:
        pkg = build_reassessment_package(db, student_id=student_id, topic_id=topic_id)
        questions = pkg["questions"]

    if not questions:
        raise ValueError("Chủ đề chưa có câu hỏi để chấm Re-assessment.")

    quiz_result = submit_quiz_attempt(
        db=db,
        student_id=student_id,
        course_id=course_id,
        questions=questions,
        answers_by_qid=answers_by_qid,
        topic_id=topic_id,
        mode="reassessment",
    )
    course_profile = analyze_student_course_gaps(db, student_id=student_id, course_id=course_id)
    recommendations = generate_course_recommendations(
        db,
        student_id=student_id,
        course_id=course_id,
        course_profile=course_profile,
    )
    return {
        "quiz_result": quiz_result,
        "course_profile": course_profile,
        "topic_profile": course_profile["topics"].get(topic_id),
        "recommendations": recommendations,
    }


# ---------------------------------------------------------------------------
# 2. SMART PRACTICE (Luyện tập nhắm đúng nhóm lỗi sai chiếm ưu thế)
# ---------------------------------------------------------------------------
def build_smart_practice_package(
    db: Session,
    student_id: int,
    topic_id: int,
    target_error_type: Optional[str] = None,
    max_questions: int = SMART_PRACTICE_DEFAULT_COUNT,
) -> dict[str, Any]:
    """
    Rút gói Smart Practice nhắm đúng nhóm lỗi sai chiếm ưu thế (`dominant_error_type`) của sinh viên tại chủ đề:
    - Nếu `target_error_type` không được chỉ định, tự động lấy `dominant_error_type` từ hồ sơ năng lực chủ đề.
    - Xếp hạng câu hỏi theo 4 mức ưu tiên:
      (0) Đúng nhóm lỗi mục tiêu & từng làm sai (`fail_count > 0` hoặc `last_is_correct == False`)
      (1) Đúng nhóm lỗi mục tiêu & chưa từng làm
      (2) Đúng nhóm lỗi mục tiêu (các câu còn lại)
      (3) Câu từng sai ở nhóm lỗi khác (bù nếu ngân hàng theo nhóm lỗi mục tiêu ít câu)
    """
    all_questions = (
        db.query(Question)
        .filter(Question.topic_id == topic_id)
        .order_by(Question.difficulty_weight.asc(), Question.id.asc())
        .all()
    )
    all_exercises = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic_id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    )

    states = (
        db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            StudentItemState.topic_id == topic_id,
        )
        .all()
    )
    q_states = {st.question_id: st for st in states if st.item_type == "question" and st.question_id is not None}
    ex_states = {st.exercise_id: st for st in states if st.item_type == "coding_exercise" and st.exercise_id is not None}

    mastery = compute_student_topic_mastery(db, student_id=student_id, topic_id=topic_id)
    detected_dominant = mastery.get("dominant_error_type")

    chosen_error: Optional[str] = (
        target_error_type if target_error_type in ERROR_TYPES else detected_dominant
    )

    scored_questions: list[tuple[tuple[int, int, int, int], Question, bool]] = []
    for q in all_questions:
        st = q_states.get(q.id)
        matches_err = bool(chosen_error and _question_matches_error_type(q, chosen_error, state=st))
        has_failed = bool(st is not None and ((st.fail_count or 0) > 0 or not st.last_is_correct))
        currently_wrong = bool(st is not None and not st.last_is_correct)
        is_unseen = st is None

        if chosen_error:
            if matches_err and currently_wrong:
                bucket = 0
            elif matches_err and has_failed:
                bucket = 1
            elif matches_err and is_unseen:
                bucket = 2
            elif matches_err:
                bucket = 3
            elif currently_wrong:
                bucket = 4
            elif has_failed:
                bucket = 5
            else:
                bucket = 6
        else:
            if currently_wrong:
                bucket = 0
            elif has_failed:
                bucket = 1
            elif is_unseen:
                bucket = 2
            else:
                bucket = 3

        sort_key = (
            bucket,
            -(st.fail_count if st else 0),
            int(q.difficulty_weight or 1),
            q.id,
        )
        scored_questions.append((sort_key, q, matches_err))

    scored_questions.sort(key=lambda x: x[0])

    # Nếu có nhóm lỗi mục tiêu và có ít nhất 1 câu khớp nhóm lỗi, ưu tiên trả đúng các câu khớp nhóm lỗi trước
    matched_only = [q for _, q, matched in scored_questions if matched]
    if chosen_error and matched_only:
        selected_questions = matched_only[:max_questions]
        matched_count = len(selected_questions)
    else:
        selected_questions = [q for _, q, _ in scored_questions[:max_questions]]
        matched_count = sum(
            1 for q in selected_questions if chosen_error and _question_matches_error_type(q, chosen_error, q_states.get(q.id))
        )

    # Lọc bài tập gõ code ưu tiên cùng nhóm lỗi hoặc từng sai
    recommended_exercises = sorted(
        all_exercises,
        key=lambda ex: (
            0 if (chosen_error and (ex.primary_error_type == chosen_error or (ex.id in ex_states and ex_states[ex.id].last_error_type == chosen_error))) else 1,
            0 if (ex.id in ex_states and not ex_states[ex.id].last_is_correct) else 1,
            int(ex.difficulty_weight or 2),
            ex.id,
        ),
    )

    return {
        "mode": "smart_practice",
        "target_error_type": chosen_error,
        "target_error_label": ERROR_TYPE_LABELS.get(chosen_error) if chosen_error else None,
        "target_error_short": ERROR_TYPE_SHORT_LABELS.get(chosen_error) if chosen_error else None,
        "detected_dominant_error": detected_dominant,
        "questions": selected_questions,
        "matched_error_count": matched_count,
        "recommended_exercises": recommended_exercises,
        "theory_count": sum(1 for q in selected_questions if q.skill_dimension != "code"),
        "code_count": sum(1 for q in selected_questions if q.skill_dimension == "code"),
    }


def submit_smart_practice_attempt(
    db: Session,
    student_id: int,
    course_id: int,
    topic_id: int,
    answers_by_qid: dict[int, Optional[str]],
    selected_question_ids: Optional[list[int]] = None,
    target_error_type: Optional[str] = None,
) -> dict[str, Any]:
    """Chấm bài Smart Practice (`mode='smart_practice'`), cập nhật Mastery + DAG Gap + Top-3 Recommendations."""
    if selected_question_ids:
        q_map = {
            q.id: q
            for q in db.query(Question)
            .filter(Question.topic_id == topic_id, Question.id.in_(selected_question_ids))
            .all()
        }
        questions = [q_map[qid] for qid in selected_question_ids if qid in q_map]
    else:
        pkg = build_smart_practice_package(
            db,
            student_id=student_id,
            topic_id=topic_id,
            target_error_type=target_error_type,
        )
        questions = pkg["questions"]

    if not questions:
        raise ValueError("Chủ đề chưa có câu hỏi để chấm Smart Practice.")

    quiz_result = submit_quiz_attempt(
        db=db,
        student_id=student_id,
        course_id=course_id,
        questions=questions,
        answers_by_qid=answers_by_qid,
        topic_id=topic_id,
        mode="smart_practice",
    )
    course_profile = analyze_student_course_gaps(db, student_id=student_id, course_id=course_id)
    recommendations = generate_course_recommendations(
        db,
        student_id=student_id,
        course_id=course_id,
        course_profile=course_profile,
    )
    return {
        "quiz_result": quiz_result,
        "course_profile": course_profile,
        "topic_profile": course_profile["topics"].get(topic_id),
        "recommendations": recommendations,
    }


# ---------------------------------------------------------------------------
# 3. SỔ TAY LỖI SAI (ERROR NOTEBOOK – Tổng hợp cả Trắc nghiệm & Gõ Code)
# ---------------------------------------------------------------------------
def get_student_error_notebook(
    db: Session,
    student_id: int,
    course_id: Optional[int] = None,
    error_type: Optional[str] = None,
    item_type: Optional[str] = None,
    leitner_box: Optional[int] = None,
    due_only: bool = False,
    now: Optional[Any] = None,
) -> dict[str, Any]:
    """
    Tổng hợp Sổ tay Lỗi sai từ `student_item_states` của sinh viên:
    - Bao gồm cả câu trắc nghiệm từng sai (`fail_count > 0` hoặc `last_is_correct == False`)
      VÀ bài tập gõ code từng lỗi (kèm mã nguồn lần nộp gần nhất, nhóm lỗi 5 loại, f_q/f_p, hộp Leitner 1–4).
    - Hỗ trợ lọc theo khóa học (`course_id`), nhóm lỗi (`error_type`), loại bài (`item_type`),
      hộp Leitner (`leitner_box` 1..4) và mục đến hạn ôn hôm nay (`due_only`: `next_review_at <= now`).
    """
    valid_box_filter = leitner_box if leitner_box in LEITNER_BOXES else None
    error_states = (
        db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            or_(
                StudentItemState.fail_count > 0,
                StudentItemState.last_is_correct.is_(False),
            ),
        )
        .order_by(StudentItemState.last_is_correct.asc(), StudentItemState.updated_at.desc(), StudentItemState.id.desc())
        .all()
    )

    if not error_states:
        empty_boxes = {b: 0 for b in LEITNER_BOXES}
        return {
            "entries": [],
            "quiz_entries": [],
            "coding_entries": [],
            "summary": {
                "total_errors": 0,
                "quiz_error_count": 0,
                "coding_error_count": 0,
                "active_unresolved_count": 0,
                "due_count": 0,
                "all_due_count": 0,
                "all_due_question_count": 0,
                "all_due_coding_count": 0,
                "box_counts": dict(empty_boxes),
                "all_box_counts": dict(empty_boxes),
                "error_distribution": {err: 0 for err in ERROR_TYPES},
                "all_error_distribution": {err: 0 for err in ERROR_TYPES},
            },
            "leitner_boxes_meta": [
                {
                    "box": b,
                    "label": LEITNER_BOX_LABELS[b],
                    "badge": LEITNER_BOX_BADGES[b],
                    "interval_days": LEITNER_INTERVAL_DAYS[b],
                    "count": 0,
                    "all_count": 0,
                }
                for b in LEITNER_BOXES
            ],
            "available_courses": [],
            "filters": {
                "course_id": course_id,
                "error_type": error_type if error_type in ERROR_TYPES else None,
                "item_type": item_type if item_type in ("question", "coding_exercise") else None,
                "leitner_box": valid_box_filter,
                "due_only": bool(due_only),
            },
        }

    topic_ids = list({st.topic_id for st in error_states if st.topic_id is not None})
    topics_map = {t.id: t for t in db.query(Topic).filter(Topic.id.in_(topic_ids)).all()} if topic_ids else {}
    course_ids = list({t.course_id for t in topics_map.values()})
    courses_map = {c.id: c for c in db.query(Course).filter(Course.id.in_(course_ids)).all()} if course_ids else {}

    q_ids = [st.question_id for st in error_states if st.item_type == "question" and st.question_id is not None]
    ex_ids = [st.exercise_id for st in error_states if st.item_type == "coding_exercise" and st.exercise_id is not None]

    questions_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(q_ids)).all()} if q_ids else {}
    exercises_map = {ex.id: ex for ex in db.query(CodingExercise).filter(CodingExercise.id.in_(ex_ids)).all()} if ex_ids else {}

    ref_now = now or utcnow()
    all_entries: list[dict[str, Any]] = []
    distribution_all: dict[str, int] = {err: 0 for err in ERROR_TYPES}
    all_box_counts: dict[int, int] = {b: 0 for b in LEITNER_BOXES}
    all_due_count = 0
    all_due_q_count = 0
    all_due_ex_count = 0
    available_courses_map: dict[int, Course] = {}

    for st in error_states:
        topic = topics_map.get(st.topic_id)
        if not topic:
            continue
        course = courses_map.get(topic.course_id)
        if not course:
            continue
        available_courses_map[course.id] = course

        box_val = clamp_leitner_box(st.leitner_box)
        leitner_days = LEITNER_INTERVAL_DAYS.get(box_val, 1)
        is_due = is_leitner_due(st, now=ref_now)

        if st.item_type == "question" and st.question_id is not None:
            q = questions_map.get(st.question_id)
            if not q:
                continue
            resolved_err = st.last_error_type if st.last_error_type in ERROR_TYPES else q.primary_error_type
            if resolved_err not in ERROR_TYPES:
                resolved_err = "concept"
            distribution_all[resolved_err] += 1

            entry = {
                "state_id": st.id,
                "item_type": "question",
                "item_type_label": "Trắc nghiệm",
                "course_id": course.id,
                "course_code": course.code,
                "course_title": course.title,
                "topic_id": topic.id,
                "topic_code": topic.code,
                "topic_title": topic.title,
                "question_id": q.id,
                "exercise_id": None,
                "title": q.prompt_md.splitlines()[0][:140] if q.prompt_md else f"Câu hỏi #{q.id}",
                "prompt_md": q.prompt_md,
                "code_snippet": q.code_snippet,
                "question_type": q.question_type,
                "question_type_label": QUESTION_TYPE_LABELS.get(q.question_type, q.question_type),
                "difficulty_label": DIFFICULTY_LABELS.get(q.difficulty_weight, f"w={q.difficulty_weight}"),
                "correct_answer": q.correct_answer.split("||")[0].strip(),
                "explanation_md": q.explanation_md or "",
                "last_submitted_answer": st.last_submitted_answer or "",
                "last_submitted_code": None,
                "best_pass_rate": round(float(st.best_pass_rate or 0.0) * 100.0, 1),
                "fail_count": int(st.fail_count or 0),
                "fail_symbol": "f_q",
                "attempt_count": int(st.attempt_count or 0),
                "effective_evidence": round(float(st.effective_evidence or 0.0), 4),
                "last_is_correct": bool(st.last_is_correct),
                "error_type": resolved_err,
                "error_label": ERROR_TYPE_LABELS.get(resolved_err, resolved_err),
                "error_short_label": ERROR_TYPE_SHORT_LABELS.get(resolved_err, resolved_err),
                "leitner_box": box_val,
                "leitner_badge": LEITNER_BOX_BADGES[box_val],
                "leitner_interval_days": leitner_days,
                "next_review_at": st.next_review_at,
                "is_due_for_review": is_due,
                "updated_at": st.updated_at,
                "retry_url": f"/courses/{course.id}/topics/{topic.id}/smart-practice?error_type={resolved_err}",
                "retry_label": "Luyện lại Smart Practice",
                "secondary_url": f"/courses/{course.id}/topics/{topic.id}/quiz",
                "secondary_label": "Mở Topic Quiz",
            }
            all_box_counts[box_val] += 1
            if is_due:
                all_due_count += 1
                all_due_q_count += 1
            all_entries.append(entry)

        elif st.item_type == "coding_exercise" and st.exercise_id is not None:
            ex = exercises_map.get(st.exercise_id)
            if not ex:
                continue
            resolved_err = st.last_error_type if st.last_error_type in ERROR_TYPES else ex.primary_error_type
            if resolved_err not in ERROR_TYPES:
                resolved_err = "application"
            distribution_all[resolved_err] += 1

            entry = {
                "state_id": st.id,
                "item_type": "coding_exercise",
                "item_type_label": "Thực hành Gõ Code",
                "course_id": course.id,
                "course_code": course.code,
                "course_title": course.title,
                "topic_id": topic.id,
                "topic_code": topic.code,
                "topic_title": topic.title,
                "question_id": None,
                "exercise_id": ex.id,
                "title": ex.title,
                "prompt_md": ex.problem_md,
                "code_snippet": None,
                "question_type": "coding_exercise",
                "question_type_label": "Interactive Coding (Pyodide)",
                "difficulty_label": DIFFICULTY_LABELS.get(ex.difficulty_weight, f"w={ex.difficulty_weight}"),
                "correct_answer": None,
                "explanation_md": ex.hint_level_1 or "",
                "last_submitted_answer": st.last_submitted_answer or "",
                "last_submitted_code": st.last_submitted_answer or (ex.starter_code or ""),
                "best_pass_rate": round(float(st.best_pass_rate or 0.0) * 100.0, 1),
                "fail_count": int(st.fail_count or 0),
                "fail_symbol": "f_p",
                "attempt_count": int(st.attempt_count or 0),
                "effective_evidence": round(float(st.effective_evidence or 0.0), 4),
                "last_is_correct": bool(st.last_is_correct),
                "error_type": resolved_err,
                "error_label": ERROR_TYPE_LABELS.get(resolved_err, resolved_err),
                "error_short_label": ERROR_TYPE_SHORT_LABELS.get(resolved_err, resolved_err),
                "leitner_box": box_val,
                "leitner_badge": LEITNER_BOX_BADGES[box_val],
                "leitner_interval_days": leitner_days,
                "next_review_at": st.next_review_at,
                "is_due_for_review": is_due,
                "updated_at": st.updated_at,
                "retry_url": f"/courses/{course.id}/topics/{topic.id}/coding/{ex.id}",
                "retry_label": "Mở Coding Lab sửa code",
                "secondary_url": f"/courses/{course.id}/topics/{topic.id}/smart-practice?error_type={resolved_err}",
                "secondary_label": "Smart Practice lỗi này",
            }
            all_box_counts[box_val] += 1
            if is_due:
                all_due_count += 1
                all_due_ex_count += 1
            all_entries.append(entry)

    # Áp dụng bộ lọc khóa học, nhóm lỗi 5 loại, loại bài, hộp Leitner và đến hạn ôn hôm nay
    valid_error_filter = error_type if error_type in ERROR_TYPES else None
    valid_item_filter = item_type if item_type in ("question", "coding_exercise") else None

    filtered_entries = []
    for entry in all_entries:
        if course_id is not None and entry["course_id"] != course_id:
            continue
        if valid_error_filter is not None and entry["error_type"] != valid_error_filter:
            continue
        if valid_item_filter is not None and entry["item_type"] != valid_item_filter:
            continue
        if valid_box_filter is not None and entry["leitner_box"] != valid_box_filter:
            continue
        if due_only and not entry["is_due_for_review"]:
            continue
        filtered_entries.append(entry)

    quiz_entries = [e for e in filtered_entries if e["item_type"] == "question"]
    coding_entries = [e for e in filtered_entries if e["item_type"] == "coding_exercise"]

    filtered_distribution: dict[str, int] = {err: 0 for err in ERROR_TYPES}
    filtered_box_counts: dict[int, int] = {b: 0 for b in LEITNER_BOXES}
    for e in filtered_entries:
        filtered_distribution[e["error_type"]] += 1
        filtered_box_counts[e["leitner_box"]] += 1

    return {
        "entries": filtered_entries,
        "quiz_entries": quiz_entries,
        "coding_entries": coding_entries,
        "summary": {
            "total_errors": len(filtered_entries),
            "quiz_error_count": len(quiz_entries),
            "coding_error_count": len(coding_entries),
            "active_unresolved_count": sum(1 for e in filtered_entries if not e["last_is_correct"]),
            "due_count": sum(1 for e in filtered_entries if e["is_due_for_review"]),
            "all_due_count": all_due_count,
            "all_due_question_count": all_due_q_count,
            "all_due_coding_count": all_due_ex_count,
            "box_counts": filtered_box_counts,
            "all_box_counts": all_box_counts,
            "error_distribution": filtered_distribution,
            "all_error_distribution": distribution_all,
        },
        "leitner_boxes_meta": [
            {
                "box": b,
                "label": LEITNER_BOX_LABELS[b],
                "badge": LEITNER_BOX_BADGES[b],
                "interval_days": LEITNER_INTERVAL_DAYS[b],
                "count": filtered_box_counts[b],
                "all_count": all_box_counts[b],
            }
            for b in LEITNER_BOXES
        ],
        "available_courses": sorted(available_courses_map.values(), key=lambda c: c.id),
        "filters": {
            "course_id": course_id,
            "error_type": valid_error_filter,
            "item_type": valid_item_filter,
            "leitner_box": valid_box_filter,
            "due_only": bool(due_only),
        },
    }
