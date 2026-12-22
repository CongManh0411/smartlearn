from datetime import datetime
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    CodingExercise,
    Course,
    CourseEnrollment,
    ERROR_TYPES,
    Question,
    StudentItemState,
    Topic,
    User,
)
from app.routers.assessment import (
    _build_question_view_models,
    _get_topic_in_readable_course,
)
from app.routers.learning import _get_readable_course
from app.schemas.assessment import QuizSubmissionRequest
from app.security import get_current_user, require_roles
from app.services.diagnostic_service import (
    build_diagnostic_test,
    build_mini_check,
    submit_diagnostic_test,
    submit_mini_check,
)
from app.services.gap_detector import analyze_student_course_gaps
from app.services.leitner_service import (
    LEITNER_BOXES,
    LEITNER_BOX_LABELS,
    LEITNER_INTERVAL_DAYS,
    build_leitner_review_session,
    submit_leitner_review_session,
)
from app.services.practice_service import (
    build_reassessment_package,
    build_smart_practice_package,
    get_student_error_notebook,
    submit_reassessment_attempt,
    submit_smart_practice_attempt,
)
from app.services.progress_service import ensure_student_enrollment
from app.services.quiz_grader import (
    DIFFICULTY_LABELS,
    ERROR_TYPE_LABELS,
    ERROR_TYPE_SHORT_LABELS,
    submit_quiz_attempt,
)

router = APIRouter(tags=["api-v1-assessment"])


def _iso(dt: Any) -> Optional[str]:
    if isinstance(dt, datetime):
        return dt.isoformat()
    return str(dt) if dt is not None else None


def _serialize_question_cards(cards: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Chuẩn hóa danh sách câu hỏi gửi xuống SPA.
    Không lộ `correct_answer`, `explanation_md` hay `distractor_error_type` trước khi nộp bài.
    """
    out: list[dict[str, Any]] = []
    for c in cards:
        q: Question = c["question"]
        t: Optional[Topic] = c.get("topic")
        st: Optional[StudentItemState] = c.get("state")
        graded: Optional[dict[str, Any]] = c.get("graded")

        graded_clean = dict(graded) if graded else None
        if graded_clean and "next_review_at" in graded_clean:
            graded_clean["next_review_at"] = _iso(graded_clean["next_review_at"])

        out.append(
            {
                "index": c["index"],
                "question_id": q.id,
                "topic_id": q.topic_id,
                "topic_code": t.code if t else None,
                "topic_title": t.title if t else None,
                "question_type": q.question_type,
                "type_label": c["type_label"],
                "skill_dimension": q.skill_dimension,
                "skill_label": c["skill_label"],
                "difficulty_weight": q.difficulty_weight,
                "difficulty_label": c["difficulty_label"],
                "primary_error_type": q.primary_error_type,
                "primary_error_short": c["primary_error_short"],
                "prompt_md": q.prompt_md,
                "code_snippet": q.code_snippet,
                "is_mcq": c["is_mcq"],
                "options": [
                    {"key": opt["key"], "text": opt["text"]}
                    for opt in (c["options"] or [])
                ],
                "state": (
                    {
                        "last_is_correct": bool(st.last_is_correct),
                        "fail_count": int(st.fail_count or 0),
                        "attempt_count": int(st.attempt_count or 0),
                        "effective_evidence": round(float(st.effective_evidence or 0.0), 4),
                        "leitner_box": int(st.leitner_box or 1),
                    }
                    if st is not None
                    else None
                ),
                "graded": graded_clean,
            }
        )
    return out


def _serialize_quiz_result(qr: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not qr:
        return None
    out = dict(qr)
    if "score_percent" not in out:
        out["score_percent"] = out.get("weighted_score_percent", out.get("raw_score_percent", 0.0))
    return out


def _serialize_starting_point(sp: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not sp:
        return None
    out = dict(sp)
    cid = out.get("course_id")
    tid = out.get("topic_id")
    act = out.get("action_type")
    if "action_url" not in out and cid:
        if act == "mini_check" and tid:
            out["action_url"] = f"/courses/{cid}/topics/{tid}/mini-check"
        elif act == "practice_coding" and tid:
            out["action_url"] = f"/courses/{cid}/topics/{tid}/coding"
        elif tid:
            out["action_url"] = f"/courses/{cid}/topics/{tid}/quiz"
        else:
            out["action_url"] = f"/courses/{cid}"
    return out


def _serialize_topic_profile(tp: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not tp:
        return None
    t_obj: Optional[Topic] = tp.get("topic")
    return {
        "topic": (
            {"id": t_obj.id, "code": t_obj.code, "title": t_obj.title}
            if t_obj is not None
            else None
        ),
        "mastery": tp.get("mastery"),
        "gap": tp.get("gap"),
        "root_gap_topic": tp.get("root_gap_topic"),
        "mini_check_targets": tp.get("mini_check_targets", []),
    }


def _serialize_course_profile(cp: Optional[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not cp:
        return None
    topics_list = []
    for item in sorted(cp.get("topics", {}).values(), key=lambda x: x["gap"]["topo_rank"]):
        serialized = _serialize_topic_profile(item)
        if serialized:
            topics_list.append(serialized)
    return {
        "thresholds": cp.get("thresholds"),
        "summary": cp.get("summary"),
        "topics": topics_list,
    }


def _serialize_exercise_brief(ex: CodingExercise) -> dict[str, Any]:
    return {
        "id": ex.id,
        "topic_id": ex.topic_id,
        "title": ex.title,
        "difficulty_weight": ex.difficulty_weight,
        "difficulty_label": DIFFICULTY_LABELS.get(ex.difficulty_weight, f"w={ex.difficulty_weight}"),
        "primary_error_type": ex.primary_error_type,
        "primary_error_short": ERROR_TYPE_SHORT_LABELS.get(ex.primary_error_type, ex.primary_error_type),
    }


def _extract_answers_map(raw_answers: dict[str, str], candidate_qids: list[int]) -> dict[int, str]:
    parsed: dict[int, str] = {}
    for k, v in raw_answers.items():
        clean_k = str(k).strip()
        if clean_k.startswith("q_"):
            clean_k = clean_k[2:]
        if clean_k.isdigit():
            parsed[int(clean_k)] = str(v) if v is not None else ""
    return {qid: parsed.get(qid, "") for qid in candidate_qids}


# ---------------------------------------------------------------------------
# 1. Diagnostic Test Đầu khóa
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/diagnostic")
def api_get_diagnostic(
    course_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, user, db)
    diag = build_diagnostic_test(db, course_id=course.id, student_id=user.id)
    enrollment = (
        db.query(CourseEnrollment)
        .filter(CourseEnrollment.student_id == user.id, CourseEnrollment.course_id == course.id)
        .first()
    )
    topics_map = {t.id: t for t in diag["ordered_topics"]}
    cards = _build_question_view_models(db, user.id, diag["questions"], topics_map=topics_map)

    return {
        "assessment_mode": "diagnostic",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": None,
        "diagnostic_completed": bool(enrollment and enrollment.diagnostic_completed),
        "topic_breakdown": diag["topic_breakdown"],
        "theory_count": diag["theory_count"],
        "code_count": diag["code_count"],
        "selected_question_ids": [q.id for q in diag["questions"]],
        "questions": _serialize_question_cards(cards),
    }


@router.post("/courses/{course_id}/diagnostic")
def api_submit_diagnostic(
    course_id: int,
    payload: QuizSubmissionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, user, db)
    diag_preview = build_diagnostic_test(db, course_id=course.id, student_id=user.id)
    if not diag_preview["questions"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Khóa học này chưa có câu hỏi để chấm Diagnostic Test.",
        )

    all_course_qids = [
        row[0]
        for row in db.query(Question.id)
        .join(Topic, Question.topic_id == Topic.id)
        .filter(Topic.course_id == course.id)
        .all()
    ]
    answers_by_qid = _extract_answers_map(payload.answers, all_course_qids)

    diag_out = submit_diagnostic_test(
        db=db,
        student_id=user.id,
        course_id=course.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=payload.selected_question_ids or None,
        mark_enrollment_completed=(user.role in ("student", "admin")),
    )
    quiz_result = diag_out["quiz_result"]
    graded_qids = [item["question_id"] for item in quiz_result["item_results"]]
    q_objs_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(graded_qids)).all()}
    ordered_graded = [q_objs_map[qid] for qid in graded_qids if qid in q_objs_map]

    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}
    topics_map = {t.id: t for t in diag_preview["ordered_topics"]}
    cards = _build_question_view_models(
        db,
        user.id,
        ordered_graded,
        result_by_qid=result_by_qid,
        topics_map=topics_map,
    )

    return {
        "assessment_mode": "diagnostic",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "diagnostic_completed": True,
        "quiz_result": _serialize_quiz_result(quiz_result),
        "starting_point": _serialize_starting_point(diag_out["starting_point"]),
        "course_profile": _serialize_course_profile(diag_out["course_profile"]),
        "questions": _serialize_question_cards(cards),
    }


# ---------------------------------------------------------------------------
# 2. Mini-Check 4 câu
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/topics/{topic_id}/mini-check")
def api_get_mini_check(
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    questions = build_mini_check(db, topic_id=topic.id, student_id=user.id)
    cards = _build_question_view_models(db, user.id, questions, topics_map={topic.id: topic})

    return {
        "assessment_mode": "mini_check",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "theory_count": sum(1 for q in questions if q.skill_dimension != "code"),
        "code_count": sum(1 for q in questions if q.skill_dimension == "code"),
        "selected_question_ids": [q.id for q in questions],
        "questions": _serialize_question_cards(cards),
    }


@router.post("/courses/{course_id}/topics/{topic_id}/mini-check")
def api_submit_mini_check(
    course_id: int,
    topic_id: int,
    payload: QuizSubmissionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    all_topic_qids = [
        row[0] for row in db.query(Question.id).filter(Question.topic_id == topic.id).all()
    ]
    if not all_topic_qids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Chủ đề {topic.code} chưa có câu hỏi để chấm Mini-Check.",
        )

    answers_by_qid = _extract_answers_map(payload.answers, all_topic_qids)
    mc_out = submit_mini_check(
        db=db,
        student_id=user.id,
        course_id=course.id,
        topic_id=topic.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=payload.selected_question_ids or None,
    )
    quiz_result = mc_out["quiz_result"]
    graded_qids = [item["question_id"] for item in quiz_result["item_results"]]
    q_objs_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(graded_qids)).all()}
    ordered_questions = [q_objs_map[qid] for qid in graded_qids if qid in q_objs_map]

    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}
    cards = _build_question_view_models(
        db,
        user.id,
        ordered_questions,
        result_by_qid=result_by_qid,
        topics_map={topic.id: topic},
    )

    return {
        "assessment_mode": "mini_check",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "quiz_result": _serialize_quiz_result(quiz_result),
        "topic_profile": _serialize_topic_profile(mc_out["topic_profile"]),
        "course_profile": _serialize_course_profile(mc_out["course_profile"]),
        "questions": _serialize_question_cards(cards),
    }


# ---------------------------------------------------------------------------
# 3. Topic Quiz
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/topics/{topic_id}/quiz")
def api_get_topic_quiz(
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    questions = (
        db.query(Question)
        .filter(Question.topic_id == topic.id)
        .order_by(Question.difficulty_weight.asc(), Question.id.asc())
        .all()
    )
    exercises = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic.id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    )
    cards = _build_question_view_models(db, user.id, questions, topics_map={topic.id: topic})
    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)

    return {
        "assessment_mode": "topic_quiz",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "topic_profile": _serialize_topic_profile(course_profile["topics"].get(topic.id)),
        "coding_exercises": [_serialize_exercise_brief(ex) for ex in exercises],
        "selected_question_ids": [q.id for q in questions],
        "questions": _serialize_question_cards(cards),
    }


@router.post("/courses/{course_id}/topics/{topic_id}/quiz")
def api_submit_topic_quiz(
    course_id: int,
    topic_id: int,
    payload: QuizSubmissionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    questions = (
        db.query(Question)
        .filter(Question.topic_id == topic.id)
        .order_by(Question.difficulty_weight.asc(), Question.id.asc())
        .all()
    )
    if not questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Chủ đề này chưa có câu hỏi trắc nghiệm để chấm điểm.",
        )

    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    answers_by_qid = _extract_answers_map(payload.answers, [q.id for q in questions])
    quiz_result = submit_quiz_attempt(
        db=db,
        student_id=user.id,
        course_id=course.id,
        questions=questions,
        answers_by_qid=answers_by_qid,
        topic_id=topic.id,
        mode="topic_quiz",
    )

    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}
    cards = _build_question_view_models(
        db,
        user.id,
        questions,
        result_by_qid=result_by_qid,
        topics_map={topic.id: topic},
    )
    exercises = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic.id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    )
    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)

    return {
        "assessment_mode": "topic_quiz",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "quiz_result": _serialize_quiz_result(quiz_result),
        "topic_profile": _serialize_topic_profile(course_profile["topics"].get(topic.id)),
        "coding_exercises": [_serialize_exercise_brief(ex) for ex in exercises],
        "questions": _serialize_question_cards(cards),
    }


# ---------------------------------------------------------------------------
# 4. Re-assessment
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/topics/{topic_id}/reassessment")
def api_get_reassessment(
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    pkg = build_reassessment_package(db, student_id=user.id, topic_id=topic.id)
    cards = _build_question_view_models(db, user.id, pkg["questions"], topics_map={topic.id: topic})
    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)

    return {
        "assessment_mode": "reassessment",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "topic_profile": _serialize_topic_profile(course_profile["topics"].get(topic.id)),
        "package_meta": {
            "unseen_question_count": pkg["unseen_question_count"],
            "fallback_question_count": pkg["fallback_question_count"],
            "total_bank_questions": pkg["total_bank_questions"],
            "bank_exhausted": pkg["bank_exhausted"],
            "exercises_exhausted": pkg["exercises_exhausted"],
            "theory_count": pkg["theory_count"],
            "code_count": pkg["code_count"],
            "warning_message": pkg["warning_message"],
            "unseen_exercises": [_serialize_exercise_brief(ex) for ex in pkg["unseen_exercises"]],
            "fallback_exercises": [_serialize_exercise_brief(ex) for ex in pkg["fallback_exercises"]],
        },
        "selected_question_ids": [q.id for q in pkg["questions"]],
        "questions": _serialize_question_cards(cards),
    }


@router.post("/courses/{course_id}/topics/{topic_id}/reassessment")
def api_submit_reassessment(
    course_id: int,
    topic_id: int,
    payload: QuizSubmissionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    all_topic_qids = [
        row[0] for row in db.query(Question.id).filter(Question.topic_id == topic.id).all()
    ]
    if not all_topic_qids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Chủ đề {topic.code} chưa có câu hỏi để chấm Re-assessment.",
        )

    answers_by_qid = _extract_answers_map(payload.answers, all_topic_qids)
    out = submit_reassessment_attempt(
        db=db,
        student_id=user.id,
        course_id=course.id,
        topic_id=topic.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=payload.selected_question_ids or None,
    )
    quiz_result = out["quiz_result"]
    graded_qids = [item["question_id"] for item in quiz_result["item_results"]]
    q_objs_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(graded_qids)).all()}
    ordered_questions = [q_objs_map[qid] for qid in graded_qids if qid in q_objs_map]
    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}

    cards = _build_question_view_models(
        db,
        user.id,
        ordered_questions,
        result_by_qid=result_by_qid,
        topics_map={topic.id: topic},
    )

    return {
        "assessment_mode": "reassessment",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "quiz_result": _serialize_quiz_result(quiz_result),
        "topic_profile": _serialize_topic_profile(out["topic_profile"]),
        "recommendations": out["recommendations"]["top_recommendations"],
        "questions": _serialize_question_cards(cards),
    }


# ---------------------------------------------------------------------------
# 5. Smart Practice
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/topics/{topic_id}/smart-practice")
def api_get_smart_practice(
    course_id: int,
    topic_id: int,
    error_type: Optional[str] = Query(default=None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    clean_err = error_type if error_type in ERROR_TYPES else None
    pkg = build_smart_practice_package(
        db,
        student_id=user.id,
        topic_id=topic.id,
        target_error_type=clean_err,
    )
    cards = _build_question_view_models(db, user.id, pkg["questions"], topics_map={topic.id: topic})
    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)

    return {
        "assessment_mode": "smart_practice",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "topic_profile": _serialize_topic_profile(course_profile["topics"].get(topic.id)),
        "available_error_types": [
            {
                "key": e,
                "short_label": ERROR_TYPE_SHORT_LABELS[e],
                "label": ERROR_TYPE_LABELS[e],
            }
            for e in ERROR_TYPES
        ],
        "package_meta": {
            "target_error_type": pkg["target_error_type"],
            "target_error_label": pkg["target_error_label"],
            "target_error_short": pkg["target_error_short"],
            "detected_dominant_error": pkg["detected_dominant_error"],
            "matched_error_count": pkg["matched_error_count"],
            "theory_count": pkg["theory_count"],
            "code_count": pkg["code_count"],
            "recommended_exercises": [
                _serialize_exercise_brief(ex) for ex in pkg["recommended_exercises"]
            ],
        },
        "selected_question_ids": [q.id for q in pkg["questions"]],
        "questions": _serialize_question_cards(cards),
    }


@router.post("/courses/{course_id}/topics/{topic_id}/smart-practice")
def api_submit_smart_practice(
    course_id: int,
    topic_id: int,
    payload: QuizSubmissionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    clean_err = (
        payload.target_error_type if payload.target_error_type in ERROR_TYPES else None
    )
    all_topic_qids = [
        row[0] for row in db.query(Question.id).filter(Question.topic_id == topic.id).all()
    ]
    if not all_topic_qids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Chủ đề {topic.code} chưa có câu hỏi để chấm Smart Practice.",
        )

    answers_by_qid = _extract_answers_map(payload.answers, all_topic_qids)
    out = submit_smart_practice_attempt(
        db=db,
        student_id=user.id,
        course_id=course.id,
        topic_id=topic.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=payload.selected_question_ids or None,
        target_error_type=clean_err,
    )
    quiz_result = out["quiz_result"]
    graded_qids = [item["question_id"] for item in quiz_result["item_results"]]
    q_objs_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(graded_qids)).all()}
    ordered_questions = [q_objs_map[qid] for qid in graded_qids if qid in q_objs_map]
    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}

    cards = _build_question_view_models(
        db,
        user.id,
        ordered_questions,
        result_by_qid=result_by_qid,
        topics_map={topic.id: topic},
    )

    return {
        "assessment_mode": "smart_practice",
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "quiz_result": _serialize_quiz_result(quiz_result),
        "topic_profile": _serialize_topic_profile(out["topic_profile"]),
        "recommendations": out["recommendations"]["top_recommendations"],
        "questions": _serialize_question_cards(cards),
    }


# ---------------------------------------------------------------------------
# 6. Sổ tay lỗi sai (Error Notebook)
# ---------------------------------------------------------------------------
@router.get("/student/error-notebook")
def api_student_error_notebook(
    course_id: Optional[int] = Query(default=None),
    error_type: Optional[str] = Query(default=None),
    item_type: Optional[str] = Query(default=None),
    leitner_box: Optional[int] = Query(default=None),
    due_only: bool = Query(default=False),
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    valid_box = leitner_box if leitner_box in LEITNER_BOXES else None
    clean_error = error_type if error_type in ERROR_TYPES else None
    clean_item = item_type if item_type in ("question", "coding_exercise") else None

    notebook = get_student_error_notebook(
        db=db,
        student_id=student.id,
        course_id=course_id,
        error_type=clean_error,
        item_type=clean_item,
        leitner_box=valid_box,
        due_only=due_only,
    )

    entries = []
    for e in notebook["entries"]:
        item = dict(e)
        item["next_review_at"] = _iso(item.get("next_review_at"))
        item["updated_at"] = _iso(item.get("updated_at"))
        entries.append(item)

    return {
        "entries": entries,
        "summary": notebook["summary"],
        "leitner_boxes_meta": notebook["leitner_boxes_meta"],
        "available_courses": [
            {"id": c.id, "code": c.code, "title": c.title}
            for c in notebook["available_courses"]
        ],
        "available_error_types": [
            {
                "key": err,
                "short_label": ERROR_TYPE_SHORT_LABELS[err],
                "label": ERROR_TYPE_LABELS[err],
            }
            for err in ERROR_TYPES
        ],
        "filters": notebook["filters"],
    }


# ---------------------------------------------------------------------------
# 7. Ôn tập ngắt quãng Leitner 4 hộp
# ---------------------------------------------------------------------------
@router.get("/student/leitner-review")
def api_get_leitner_review(
    course_id: Optional[int] = Query(default=None),
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    session_pkg = build_leitner_review_session(
        db=db,
        student_id=student.id,
        course_id=course_id,
    )
    cards = _build_question_view_models(
        db=db,
        user_id=student.id,
        questions=session_pkg["questions"],
        topics_map=session_pkg["topics_map"],
    )

    coding_cards = []
    for cc in session_pkg["due_coding_cards"]:
        entry = dict(cc)
        entry["next_review_at"] = _iso(entry.get("next_review_at"))
        coding_cards.append(entry)

    return {
        "selected_course_id": session_pkg["selected_course_id"],
        "available_courses": [
            {"id": c.id, "code": c.code, "title": c.title}
            for c in session_pkg["available_courses"]
        ],
        "leitner_summary": session_pkg["leitner_summary"],
        "leitner_boxes_meta": [
            {
                "box": b,
                "label": LEITNER_BOX_LABELS[b],
                "interval_days": LEITNER_INTERVAL_DAYS[b],
            }
            for b in LEITNER_BOXES
        ],
        "total_due_questions": session_pkg["total_due_questions"],
        "selected_question_ids": [q.id for q in session_pkg["questions"]],
        "questions": _serialize_question_cards(cards),
        "due_coding_cards": coding_cards,
    }


@router.post("/student/leitner-review")
def api_submit_leitner_review(
    payload: QuizSubmissionRequest,
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    selected_qids = list(payload.selected_question_ids or [])
    if not selected_qids:
        for k in payload.answers.keys():
            clean_k = str(k).strip()
            if clean_k.startswith("q_"):
                clean_k = clean_k[2:]
            if clean_k.isdigit():
                selected_qids.append(int(clean_k))

    if not selected_qids:
        preview_pkg = build_leitner_review_session(
            db=db,
            student_id=student.id,
            course_id=payload.course_id,
        )
        selected_qids = [q.id for q in preview_pkg["questions"]]

    if not selected_qids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hiện không có câu hỏi trắc nghiệm nào đến hạn ôn tập Leitner hôm nay.",
        )

    answers_by_qid = _extract_answers_map(payload.answers, selected_qids)
    review_result = submit_leitner_review_session(
        db=db,
        student_id=student.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=selected_qids,
        course_id=payload.course_id,
    )

    result_by_qid = {item["question_id"]: item for item in review_result["item_results"]}
    cards = _build_question_view_models(
        db=db,
        user_id=student.id,
        questions=review_result["ordered_questions"],
        result_by_qid=result_by_qid,
        topics_map=review_result["topics_map"],
    )

    serialized_items = []
    for item in review_result["item_results"]:
        entry = dict(item)
        entry["next_review_at"] = _iso(entry.get("next_review_at"))
        serialized_items.append(entry)

    return {
        "review_result": {
            "attempt_ids": review_result["attempt_ids"],
            "total_items": review_result["total_items"],
            "correct_items": review_result["correct_items"],
            "score_percent": review_result["score_percent"],
            "promoted_count": review_result["promoted_count"],
            "reset_to_box1_count": review_result["reset_to_box1_count"],
            "error_counts": review_result["error_counts"],
            "dominant_error_type": review_result["dominant_error_type"],
            "dominant_error_label": review_result["dominant_error_label"],
            "item_results": serialized_items,
        },
        "leitner_summary": review_result["leitner_summary"],
        "questions": _serialize_question_cards(cards),
    }


# ---------------------------------------------------------------------------
# 8. Coding Lab Metadata cho SPA (dùng song song với /api/coding/{id}/test-suite & /submit)
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/topics/{topic_id}/coding")
def api_topic_coding_entry(
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    exercises = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic.id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    )
    return {
        "course_id": course.id,
        "topic_id": topic.id,
        "first_exercise_id": exercises[0].id if exercises else None,
        "exercises": [_serialize_exercise_brief(ex) for ex in exercises],
    }


@router.get("/coding/{exercise_id}")
def api_get_coding_lab_detail(
    exercise_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    exercise = db.get(CodingExercise, exercise_id)
    if not exercise:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy bài tập gõ code.",
        )
    topic = db.get(Topic, exercise.topic_id)
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy chủ đề của bài tập.",
        )
    course = _get_readable_course(topic.course_id, user, db)

    sibling_exercises = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic.id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    )
    sibling_states = {
        st.exercise_id: st
        for st in db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == user.id,
            StudentItemState.exercise_id.in_([ex.id for ex in sibling_exercises]),
        )
        .all()
        if st.exercise_id is not None
    }

    ordered_cases = sorted(exercise.test_cases, key=lambda tc: (tc.order_index, tc.id))
    sample_cases = [
        {
            "id": tc.id,
            "order_index": tc.order_index,
            "description": tc.description,
            "input_data": tc.input_data,
            "expected_output": tc.expected_output,
        }
        for tc in ordered_cases
        if not tc.is_hidden
    ]
    hidden_count = sum(1 for tc in ordered_cases if tc.is_hidden)

    state = sibling_states.get(exercise.id)
    initial_code = (
        state.last_submitted_answer
        if (state and state.last_submitted_answer)
        else (exercise.starter_code or "")
    )

    return {
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {"id": topic.id, "code": topic.code, "title": topic.title},
        "exercise": {
            "id": exercise.id,
            "title": exercise.title,
            "problem_md": exercise.problem_md,
            "starter_code": exercise.starter_code or "",
            "difficulty_weight": exercise.difficulty_weight,
            "difficulty_label": DIFFICULTY_LABELS.get(
                exercise.difficulty_weight, f"w={exercise.difficulty_weight}"
            ),
            "hint_level_1": exercise.hint_level_1,
            "hint_level_2": exercise.hint_level_2,
            "primary_error_type": exercise.primary_error_type,
            "primary_error_short": ERROR_TYPE_SHORT_LABELS.get(
                exercise.primary_error_type, exercise.primary_error_type
            ),
            "time_limit_sec": exercise.time_limit_sec,
        },
        "initial_code": initial_code,
        "sample_cases": sample_cases,
        "hidden_count": hidden_count,
        "total_cases": len(ordered_cases),
        "state": (
            {
                "last_is_correct": bool(state.last_is_correct),
                "fail_count": int(state.fail_count or 0),
                "attempt_count": int(state.attempt_count or 0),
                "best_pass_rate": round(float(state.best_pass_rate or 0.0), 4),
                "effective_evidence": round(float(state.effective_evidence or 0.0), 4),
                "leitner_box": int(state.leitner_box or 1),
            }
            if state is not None
            else None
        ),
        "sibling_exercises": [
            {
                "id": ex.id,
                "title": ex.title,
                "difficulty_label": DIFFICULTY_LABELS.get(
                    ex.difficulty_weight, f"w={ex.difficulty_weight}"
                ),
                "is_solved": bool(
                    ex.id in sibling_states and sibling_states[ex.id].last_is_correct
                ),
            }
            for ex in sibling_exercises
        ],
    }
