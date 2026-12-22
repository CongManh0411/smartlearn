"""
Dịch vụ Lặp lại Ngắt quãng Cơ bản (Basic Spaced Repetition) theo Mô hình Leitner 4 Hộp – Chặng 6.

Bám sát Mục 5.6 & Mục 7.5 Đề xuất Đề tài SmartLearn:
- Lịch 4 hộp cố định trên `student_item_states` (`leitner_box`, `next_review_at`):
    + Hộp 1: 1 ngày
    + Hộp 2: 3 ngày
    + Hộp 3: 7 ngày
    + Hộp 4: 14 ngày
- Quy tắc chuyển hộp:
    + Khi trả lời SAI bất kỳ câu hỏi hoặc bài tập code nào:
      Đưa ngay về Hộp 1 (`leitner_box = 1`), đặt `next_review_at = now + 1 ngày`
      (với câu hỏi trắc nghiệm đặt `e_q = 0.0`).
    + Khi ôn tập trả lời ĐÚNG mục đang nằm trong Sổ tay lỗi sai (`fail_count > 0`):
      Tăng 1 hộp `leitner_box = min(4, current_box + 1)` và đặt `next_review_at = now + interval[leitner_box]`.
    + Mục trả lời đúng ngay từ lần đầu (`fail_count == 0`) không nằm trong Sổ tay lỗi sai (`next_review_at = None`).
- Tích hợp Sổ tay lỗi sai (`/student/error-notebook`) & Phiên Ôn tập Leitner đến hạn (`/student/leitner-review`).
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta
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

LEITNER_BOXES: tuple[int, int, int, int] = (1, 2, 3, 4)

LEITNER_INTERVAL_DAYS: dict[int, int] = {
    1: 1,
    2: 3,
    3: 7,
    4: 14,
}

LEITNER_BOX_LABELS: dict[int, str] = {
    1: "Hộp 1 (1 ngày)",
    2: "Hộp 2 (3 ngày)",
    3: "Hộp 3 (7 ngày)",
    4: "Hộp 4 (14 ngày)",
}

LEITNER_BOX_BADGES: dict[int, str] = {
    1: "bg-danger-subtle text-danger border border-danger-subtle",
    2: "bg-warning-subtle text-warning-emphasis border border-warning-subtle",
    3: "bg-info-subtle text-info-emphasis border border-info-subtle",
    4: "bg-success-subtle text-success border border-success-subtle",
}

DEFAULT_LEITNER_REVIEW_LIMIT = 12


def clamp_leitner_box(box: Optional[int]) -> int:
    """Chuẩn hóa chỉ số hộp Leitner luôn nằm trong đoạn [1..4]."""
    try:
        val = int(box or 1)
    except (TypeError, ValueError):
        val = 1
    return max(1, min(4, val))


def compute_leitner_transition(
    current_box: Optional[int],
    is_correct: bool,
    fail_count: int,
    is_new_state: bool = False,
    now: Optional[datetime] = None,
) -> tuple[int, Optional[datetime]]:
    """
    Tính `(new_leitner_box, next_review_at)` thuần toán học cho một lần nộp câu hỏi / bài tập code:
    - Nếu `is_correct == False`: luôn đưa về Hộp 1 và đặt `next_review_at = ref_now + 1 ngày`.
    - Nếu `is_correct == True`:
        + Mục đang thuộc Sổ tay lỗi sai (`fail_count > 0` và không phải lần đầu làm đúng ngay):
          tăng 1 hộp `min(4, box + 1)` và đặt `next_review_at = ref_now + interval[new_box]` ngày.
        + Mục chưa từng sai (`fail_count <= 0`): giữ Hộp 1, `next_review_at = None`.
    """
    ref_now = now or utcnow()
    box = clamp_leitner_box(current_box)

    if not is_correct:
        return 1, ref_now + timedelta(days=LEITNER_INTERVAL_DAYS[1])

    if not is_new_state and int(fail_count or 0) > 0:
        new_box = min(4, box + 1)
        interval_days = LEITNER_INTERVAL_DAYS[new_box]
        return new_box, ref_now + timedelta(days=interval_days)

    if int(fail_count or 0) > 0:
        interval_days = LEITNER_INTERVAL_DAYS[box]
        return box, ref_now + timedelta(days=interval_days)

    return 1, None


def sync_item_state_leitner(
    state: StudentItemState,
    is_correct: bool,
    is_new_state: bool = False,
    now: Optional[datetime] = None,
) -> dict[str, Any]:
    """
    Đồng bộ trực tiếp `leitner_box` và `next_review_at` trên đối tượng `StudentItemState`
    (được gọi thống nhất từ cả `quiz_grader.py` và `coding_grader.py`).
    Khi trả lời sai câu hỏi (`item_type == 'question'`), đảm bảo `effective_evidence` (`e_q`) = 0.0.
    """
    ref_now = now or utcnow()
    prev_box = clamp_leitner_box(state.leitner_box)
    new_box, next_review = compute_leitner_transition(
        current_box=prev_box,
        is_correct=is_correct,
        fail_count=int(state.fail_count or 0),
        is_new_state=is_new_state,
        now=ref_now,
    )
    state.leitner_box = new_box
    state.next_review_at = next_review
    if not is_correct and state.item_type == "question":
        state.effective_evidence = 0.0

    return {
        "previous_box": prev_box,
        "leitner_box": new_box,
        "interval_days": LEITNER_INTERVAL_DAYS[new_box],
        "next_review_at": next_review,
        "promoted": bool(is_correct and not is_new_state and int(state.fail_count or 0) > 0 and new_box > prev_box),
        "reset_to_box1": bool(not is_correct),
    }


def is_in_error_notebook(state: StudentItemState) -> bool:
    """Kiểm tra bản ghi có thuộc Sổ tay lỗi sai (`fail_count > 0` hoặc lần gần nhất đang sai)."""
    return int(state.fail_count or 0) > 0 or not bool(state.last_is_correct)


def is_leitner_due(state: StudentItemState, now: Optional[datetime] = None) -> bool:
    """
    Kiểm tra mục trong Sổ tay lỗi sai đã đến hạn ôn hôm nay (`next_review_at <= now`).
    Nếu bản ghi lỗi lịch sử chưa được đặt `next_review_at` (`None`), mặc định coi là đã đến hạn ôn.
    """
    if not is_in_error_notebook(state):
        return False
    ref_now = now or utcnow()
    if state.next_review_at is None:
        return True
    return state.next_review_at <= ref_now


def get_student_leitner_summary(
    db: Session,
    student_id: int,
    course_id: Optional[int] = None,
    now: Optional[datetime] = None,
) -> dict[str, Any]:
    """
    Tổng hợp thống kê 4 hộp Leitner và danh sách mục đến hạn ôn hôm nay của sinh viên
    (hỗ trợ lọc theo `course_id` cho Dashboard Sinh viên và Sổ tay Lỗi sai).
    """
    ref_now = now or utcnow()
    query = db.query(StudentItemState).filter(
        StudentItemState.student_id == student_id,
        or_(
            StudentItemState.fail_count > 0,
            StudentItemState.last_is_correct.is_(False),
        ),
    )
    if course_id is not None:
        course_topic_ids = [
            row[0] for row in db.query(Topic.id).filter(Topic.course_id == course_id).all()
        ]
        if not course_topic_ids:
            return _empty_leitner_summary()
        query = query.filter(StudentItemState.topic_id.in_(course_topic_ids))

    states = query.all()
    if not states:
        return _empty_leitner_summary()

    box_counts: dict[int, int] = {b: 0 for b in LEITNER_BOXES}
    due_by_box: dict[int, int] = {b: 0 for b in LEITNER_BOXES}
    upcoming_by_box: dict[int, list[datetime]] = {b: [] for b in LEITNER_BOXES}
    due_total = 0
    due_questions = 0
    due_coding = 0
    upcoming_dates: list[datetime] = []

    for st in states:
        box = clamp_leitner_box(st.leitner_box)
        box_counts[box] += 1
        due = is_leitner_due(st, now=ref_now)
        if due:
            due_total += 1
            due_by_box[box] += 1
            if st.item_type == "coding_exercise":
                due_coding += 1
            else:
                due_questions += 1
        elif st.next_review_at is not None:
            upcoming_dates.append(st.next_review_at)
            upcoming_by_box[box].append(st.next_review_at)

    next_upcoming = min(upcoming_dates) if upcoming_dates else None
    boxes_detail = [
        {
            "box": b,
            "label": LEITNER_BOX_LABELS[b],
            "badge": LEITNER_BOX_BADGES[b],
            "interval_days": LEITNER_INTERVAL_DAYS[b],
            "count": box_counts[b],
            "due_count": due_by_box[b],
            "next_review_at": min(upcoming_by_box[b]).isoformat() if upcoming_by_box[b] else None,
        }
        for b in LEITNER_BOXES
    ]

    return {
        "total_items": len(states),
        "due_today_count": due_total,
        "due_question_count": due_questions,
        "due_coding_count": due_coding,
        "box_counts": box_counts,
        "due_by_box": due_by_box,
        "boxes": boxes_detail,
        "next_upcoming_review_at": next_upcoming.isoformat() if next_upcoming else None,
    }


def _empty_leitner_summary() -> dict[str, Any]:
    return {
        "total_items": 0,
        "due_today_count": 0,
        "due_question_count": 0,
        "due_coding_count": 0,
        "box_counts": {b: 0 for b in LEITNER_BOXES},
        "due_by_box": {b: 0 for b in LEITNER_BOXES},
        "boxes": [
            {
                "box": b,
                "label": LEITNER_BOX_LABELS[b],
                "badge": LEITNER_BOX_BADGES[b],
                "interval_days": LEITNER_INTERVAL_DAYS[b],
                "count": 0,
                "due_count": 0,
                "next_review_at": None,
            }
            for b in LEITNER_BOXES
        ],
        "next_upcoming_review_at": None,
    }


def build_leitner_review_session(
    db: Session,
    student_id: int,
    course_id: Optional[int] = None,
    max_questions: int = DEFAULT_LEITNER_REVIEW_LIMIT,
    now: Optional[datetime] = None,
) -> dict[str, Any]:
    """
    Khởi tạo phiên Ôn tập Leitner đến hạn (`next_review_at <= now`) từ Sổ tay lỗi sai:
    - Ưu tiên các mục ở Hộp thấp (Hộp 1 -> Hộp 4), đến hạn sớm nhất và có `fail_count` cao.
    - Trả về danh sách câu hỏi trắc nghiệm đến hạn để làm trực tiếp trên trang `/student/leitner-review`
      kèm danh sách bài tập Gõ Code đến hạn (có link mở thẳng Coding Lab để nộp code).
    """
    from app.services.quiz_grader import DIFFICULTY_LABELS, ERROR_TYPE_LABELS, ERROR_TYPE_SHORT_LABELS

    ref_now = now or utcnow()
    error_states = (
        db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            or_(
                StudentItemState.fail_count > 0,
                StudentItemState.last_is_correct.is_(False),
            ),
        )
        .all()
    )

    topic_ids = list({st.topic_id for st in error_states if st.topic_id is not None})
    topics_map = {t.id: t for t in db.query(Topic).filter(Topic.id.in_(topic_ids)).all()} if topic_ids else {}
    course_ids = list({t.course_id for t in topics_map.values()})
    courses_map = {c.id: c for c in db.query(Course).filter(Course.id.in_(course_ids)).all()} if course_ids else {}
    available_courses = sorted(courses_map.values(), key=lambda c: c.id)

    due_states: list[StudentItemState] = []
    for st in error_states:
        topic = topics_map.get(st.topic_id)
        if not topic or topic.course_id not in courses_map:
            continue
        if course_id is not None and topic.course_id != course_id:
            continue
        if is_leitner_due(st, now=ref_now):
            due_states.append(st)

    due_states.sort(
        key=lambda st: (
            clamp_leitner_box(st.leitner_box),
            0 if not st.last_is_correct else 1,
            st.next_review_at or datetime.min,
            -(st.fail_count or 0),
            st.id,
        )
    )

    due_q_states = [st for st in due_states if st.item_type == "question" and st.question_id is not None]
    due_ex_states = [st for st in due_states if st.item_type == "coding_exercise" and st.exercise_id is not None]

    selected_q_states = due_q_states[: max(1, int(max_questions))]
    q_ids = [st.question_id for st in selected_q_states if st.question_id is not None]
    q_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(q_ids)).all()} if q_ids else {}

    questions: list[Question] = []
    state_by_qid: dict[int, StudentItemState] = {}
    for st in selected_q_states:
        q = q_map.get(st.question_id)
        if q is not None:
            questions.append(q)
            state_by_qid[q.id] = st

    ex_ids = [st.exercise_id for st in due_ex_states if st.exercise_id is not None]
    ex_map = {
        ex.id: ex for ex in db.query(CodingExercise).filter(CodingExercise.id.in_(ex_ids)).all()
    } if ex_ids else {}

    due_coding_cards: list[dict[str, Any]] = []
    for st in due_ex_states:
        ex = ex_map.get(st.exercise_id)
        topic = topics_map.get(st.topic_id)
        if not ex or not topic:
            continue
        course = courses_map.get(topic.course_id)
        if not course:
            continue
        box = clamp_leitner_box(st.leitner_box)
        err = st.last_error_type if st.last_error_type in ERROR_TYPES else ex.primary_error_type
        if err not in ERROR_TYPES:
            err = "application"
        due_coding_cards.append(
            {
                "state_id": st.id,
                "exercise_id": ex.id,
                "title": ex.title,
                "course_id": course.id,
                "course_code": course.code,
                "topic_id": topic.id,
                "topic_code": topic.code,
                "topic_title": topic.title,
                "difficulty_label": DIFFICULTY_LABELS.get(ex.difficulty_weight, f"w={ex.difficulty_weight}"),
                "leitner_box": box,
                "leitner_label": LEITNER_BOX_LABELS[box],
                "leitner_badge": LEITNER_BOX_BADGES[box],
                "fail_count": int(st.fail_count or 0),
                "best_pass_rate": round(float(st.best_pass_rate or 0.0) * 100.0, 1),
                "last_is_correct": bool(st.last_is_correct),
                "error_type": err,
                "error_short_label": ERROR_TYPE_SHORT_LABELS.get(err, err),
                "error_label": ERROR_TYPE_LABELS.get(err, err),
                "next_review_at": st.next_review_at,
                "coding_url": f"/courses/{course.id}/topics/{topic.id}/coding/{ex.id}",
            }
        )

    leitner_summary = get_student_leitner_summary(db, student_id=student_id, course_id=course_id, now=ref_now)

    return {
        "questions": questions,
        "state_by_qid": state_by_qid,
        "total_due_questions": len(due_q_states),
        "due_coding_cards": due_coding_cards,
        "topics_map": topics_map,
        "courses_map": courses_map,
        "available_courses": available_courses,
        "selected_course_id": course_id,
        "leitner_summary": leitner_summary,
    }


def submit_leitner_review_session(
    db: Session,
    student_id: int,
    answers_by_qid: dict[int, Optional[str]],
    selected_question_ids: Optional[list[int]] = None,
    course_id: Optional[int] = None,
) -> dict[str, Any]:
    """
    Chấm phiên Ôn tập Leitner đến hạn (hỗ trợ câu hỏi trải trên một hoặc nhiều khóa học):
    - Ghi lại hộp Leitner trước và sau khi chấm cho từng câu hỏi (`previous_leitner_box` -> `leitner_box`).
    - Tự động cập nhật `e_q`, `MasterySnapshot` và lịch hẹn ôn tập `next_review_at` (1/3/7/14 ngày).
    """
    from app.services.quiz_grader import ERROR_TYPE_LABELS, submit_quiz_attempt

    target_qids: list[int] = []
    if selected_question_ids:
        target_qids = list(dict.fromkeys(int(qid) for qid in selected_question_ids))
    elif answers_by_qid:
        target_qids = list(dict.fromkeys(int(qid) for qid in answers_by_qid.keys()))
    else:
        session_pkg = build_leitner_review_session(db, student_id=student_id, course_id=course_id)
        target_qids = [q.id for q in session_pkg["questions"]]

    if not target_qids:
        raise ValueError("Không có câu hỏi nào đến hạn trong phiên ôn tập Leitner.")

    q_objs = db.query(Question).filter(Question.id.in_(target_qids)).all()
    q_map = {q.id: q for q in q_objs}
    ordered_questions = [q_map[qid] for qid in target_qids if qid in q_map]
    if not ordered_questions:
        raise ValueError("Không tìm thấy câu hỏi hợp lệ để chấm ôn tập Leitner.")

    topic_ids = list({q.topic_id for q in ordered_questions})
    topics_map = {t.id: t for t in db.query(Topic).filter(Topic.id.in_(topic_ids)).all()}

    prev_states = {
        st.question_id: clamp_leitner_box(st.leitner_box)
        for st in db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            StudentItemState.question_id.in_([q.id for q in ordered_questions]),
        )
        .all()
        if st.question_id is not None
    }

    questions_by_course: dict[int, list[Question]] = defaultdict(list)
    for q in ordered_questions:
        t = topics_map.get(q.topic_id)
        if t is not None:
            questions_by_course[t.course_id].append(q)

    all_item_results_by_qid: dict[int, dict[str, Any]] = {}
    attempt_ids: list[int] = []
    total_correct = 0
    error_counts: dict[str, int] = {err: 0 for err in ERROR_TYPES}

    for cid, course_questions in questions_by_course.items():
        c_topic_ids = {q.topic_id for q in course_questions}
        single_tid = next(iter(c_topic_ids)) if len(c_topic_ids) == 1 else None
        res = submit_quiz_attempt(
            db=db,
            student_id=student_id,
            course_id=cid,
            questions=course_questions,
            answers_by_qid=answers_by_qid,
            topic_id=single_tid,
            mode="smart_practice",
        )
        attempt_ids.append(res["attempt_id"])
        total_correct += int(res["correct_items"])
        for err_key, cnt in res["error_counts"].items():
            if err_key in error_counts:
                error_counts[err_key] += int(cnt)
        for item in res["item_results"]:
            all_item_results_by_qid[item["question_id"]] = item

    updated_states = {
        st.question_id: st
        for st in db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            StudentItemState.question_id.in_([q.id for q in ordered_questions]),
        )
        .all()
        if st.question_id is not None
    }

    ordered_results: list[dict[str, Any]] = []
    promoted_count = 0
    reset_count = 0
    for q in ordered_questions:
        item = all_item_results_by_qid.get(q.id)
        if not item:
            continue
        prev_box = prev_states.get(q.id, 1)
        st = updated_states.get(q.id)
        new_box = clamp_leitner_box(st.leitner_box if st else item.get("leitner_box", 1))
        interval_days = LEITNER_INTERVAL_DAYS[new_box]
        is_corr = bool(item["is_correct"])
        if is_corr:
            promoted_count += 1
        else:
            reset_count += 1
        item.update(
            {
                "previous_leitner_box": prev_box,
                "leitner_box": new_box,
                "leitner_label": LEITNER_BOX_LABELS[new_box],
                "leitner_interval_days": interval_days,
                "next_review_at": st.next_review_at if st else None,
                "box_transition_label": (
                    f"Hộp {prev_box} → Hộp {new_box} (ôn lại sau {interval_days} ngày)"
                    if is_corr
                    else "Đưa về Hộp 1 (ôn lại sau 1 ngày, e_q = 0)"
                ),
            }
        )
        ordered_results.append(item)

    total_items = len(ordered_results)
    score_pct = round((total_correct / total_items) * 100.0, 2) if total_items > 0 else 0.0
    non_zero_err = {k: v for k, v in error_counts.items() if v > 0}
    dom_err = max(non_zero_err.items(), key=lambda kv: kv[1])[0] if non_zero_err else None

    refreshed_summary = get_student_leitner_summary(db, student_id=student_id, course_id=course_id)

    return {
        "attempt_ids": attempt_ids,
        "total_items": total_items,
        "correct_items": total_correct,
        "score_percent": score_pct,
        "promoted_count": promoted_count,
        "reset_to_box1_count": reset_count,
        "error_counts": error_counts,
        "dominant_error_type": dom_err,
        "dominant_error_label": ERROR_TYPE_LABELS.get(dom_err) if dom_err else None,
        "item_results": ordered_results,
        "ordered_questions": ordered_questions,
        "topics_map": topics_map,
        "leitner_summary": refreshed_summary,
    }
