from pathlib import Path
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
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
from app.routers.learning import _get_readable_course
from app.security import flash_message, get_current_user, pop_flashes, require_roles
from app.services.coding_grader import grade_coding_submission, normalize_code_output
from app.services.diagnostic_service import (
    build_diagnostic_test,
    build_mini_check,
    submit_diagnostic_test,
    submit_mini_check,
)
from app.services.gap_detector import analyze_student_course_gaps
from app.services.leitner_service import (
    LEITNER_BOXES,
    LEITNER_BOX_BADGES,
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
    QUESTION_TYPE_LABELS,
    SKILL_DIMENSION_LABELS,
    normalize_options,
    submit_quiz_attempt,
)
from app.services.recommendation_engine import generate_course_recommendations

router = APIRouter(tags=["assessment"])
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


class CodingSubmitPayload(BaseModel):
    code: str = ""
    execution_results: list[dict[str, Any]] = Field(default_factory=list)


def _get_topic_in_readable_course(
    course_id: int,
    topic_id: int,
    user: User,
    db: Session,
) -> tuple[Course, Topic]:
    course = _get_readable_course(course_id, user, db)
    topic = db.get(Topic, topic_id)
    if not topic or topic.course_id != course.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy chủ đề trong khóa học này.",
        )
    return course, topic


def _build_question_view_models(
    db: Session,
    user_id: int,
    questions: list[Question],
    result_by_qid: Optional[dict[int, dict[str, Any]]] = None,
    topics_map: Optional[dict[int, Topic]] = None,
) -> list[dict[str, Any]]:
    q_ids = [q.id for q in questions]
    states_map: dict[int, StudentItemState] = {}
    if q_ids:
        states = (
            db.query(StudentItemState)
            .filter(
                StudentItemState.student_id == user_id,
                StudentItemState.question_id.in_(q_ids),
            )
            .all()
        )
        states_map = {st.question_id: st for st in states if st.question_id is not None}

    if topics_map is None:
        t_ids = list({q.topic_id for q in questions if q.topic_id is not None})
        topics_map = (
            {t.id: t for t in db.query(Topic).filter(Topic.id.in_(t_ids)).all()}
            if t_ids
            else {}
        )

    items: list[dict[str, Any]] = []
    for idx, q in enumerate(questions, start=1):
        options = normalize_options(q.options_json)
        code_lines: list[tuple[int, str]] = []
        if q.code_snippet:
            raw_lines = q.code_snippet.replace("\r\n", "\n").rstrip("\n").split("\n")
            code_lines = [(line_no, text) for line_no, text in enumerate(raw_lines, start=1)]

        st = states_map.get(q.id)
        graded = result_by_qid.get(q.id) if result_by_qid else None
        t_obj = topics_map.get(q.topic_id)
        items.append(
            {
                "index": idx,
                "question": q,
                "topic": t_obj,
                "type_label": QUESTION_TYPE_LABELS.get(q.question_type, q.question_type),
                "skill_label": SKILL_DIMENSION_LABELS.get(q.skill_dimension, q.skill_dimension),
                "difficulty_label": DIFFICULTY_LABELS.get(q.difficulty_weight, f"w={q.difficulty_weight}"),
                "primary_error_short": ERROR_TYPE_SHORT_LABELS.get(q.primary_error_type, q.primary_error_type),
                "options": options,
                "is_mcq": bool(options) and q.question_type != "fill_in_code",
                "code_lines": code_lines,
                "state": st,
                "graded": graded,
            }
        )
    return items


def _parse_selected_qids(raw_csv: Optional[str]) -> list[int]:
    if not raw_csv:
        return []
    out: list[int] = []
    for token in str(raw_csv).split(","):
        token = token.strip()
        if token.isdigit():
            out.append(int(token))
    return out


# ---------------------------------------------------------------------------
# 1. Diagnostic Test Đầu khóa (12–16 câu phân tầng theo thứ tự Topo)
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/diagnostic")
def course_diagnostic_page(
    request: Request,
    course_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, user, db)
    diag = build_diagnostic_test(db, course_id=course.id, student_id=user.id)
    if not diag["questions"]:
        flash_message(request, "warning", "Khóa học này hiện chưa có câu hỏi để tạo bài Diagnostic Test.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    enrollment = (
        db.query(CourseEnrollment)
        .filter(CourseEnrollment.student_id == user.id, CourseEnrollment.course_id == course.id)
        .first()
    )
    topics_map = {t.id: t for t in diag["ordered_topics"]}
    question_cards = _build_question_view_models(db, user.id, diag["questions"], topics_map=topics_map)
    selected_qids_csv = ",".join(str(q.id) for q in diag["questions"])

    return templates.TemplateResponse(
        request=request,
        name="assessments/diagnostic_test.html",
        context={
            "user": user,
            "course": course,
            "topic": None,
            "assessment_mode": "diagnostic",
            "diagnostic_completed": bool(enrollment and enrollment.diagnostic_completed),
            "topic_breakdown": diag["topic_breakdown"],
            "theory_count": diag["theory_count"],
            "code_count": diag["code_count"],
            "selected_qids_csv": selected_qids_csv,
            "question_cards": question_cards,
            "quiz_result": None,
            "course_profile": None,
            "topic_profile": None,
            "starting_point": None,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/courses/{course_id}/diagnostic")
async def submit_course_diagnostic(
    request: Request,
    course_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, user, db)
    form_data = await request.form()
    selected_qids = _parse_selected_qids(form_data.get("selected_qids"))

    diag_preview = build_diagnostic_test(db, course_id=course.id, student_id=user.id)
    if not diag_preview["questions"]:
        flash_message(request, "warning", "Khóa học này chưa có câu hỏi để chấm Diagnostic Test.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    all_course_qids = [
        row[0]
        for row in db.query(Question.id)
        .join(Topic, Question.topic_id == Topic.id)
        .filter(Topic.course_id == course.id)
        .all()
    ]
    answers_by_qid: dict[int, Optional[str]] = {}
    for qid in all_course_qids:
        val = form_data.get(f"q_{qid}")
        answers_by_qid[qid] = str(val) if val is not None else ""

    diag_out = submit_diagnostic_test(
        db=db,
        student_id=user.id,
        course_id=course.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=selected_qids or None,
        mark_enrollment_completed=(user.role in ("student", "admin")),
    )
    quiz_result = diag_out["quiz_result"]
    graded_qids = [item["question_id"] for item in quiz_result["item_results"]]
    q_objs_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(graded_qids)).all()}
    ordered_graded_questions = [q_objs_map[qid] for qid in graded_qids if qid in q_objs_map]

    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}
    topics_map = {t.id: t for t in diag_preview["ordered_topics"]}
    question_cards = _build_question_view_models(
        db,
        user.id,
        ordered_graded_questions,
        result_by_qid=result_by_qid,
        topics_map=topics_map,
    )

    return templates.TemplateResponse(
        request=request,
        name="assessments/diagnostic_test.html",
        context={
            "user": user,
            "course": course,
            "topic": None,
            "assessment_mode": "diagnostic",
            "diagnostic_completed": True,
            "topic_breakdown": diag_preview["topic_breakdown"],
            "theory_count": sum(1 for q in ordered_graded_questions if q.skill_dimension != "code"),
            "code_count": sum(1 for q in ordered_graded_questions if q.skill_dimension == "code"),
            "selected_qids_csv": ",".join(str(q.id) for q in ordered_graded_questions),
            "question_cards": question_cards,
            "quiz_result": quiz_result,
            "course_profile": diag_out["course_profile"],
            "topic_profile": None,
            "starting_point": diag_out["starting_point"],
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


# ---------------------------------------------------------------------------
# 2. Mini-Check 4 câu xác minh chủ đề tiên quyết khi C(u) < 0.50 (Mục 7.2 B2)
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/topics/{topic_id}/mini-check")
def topic_mini_check_page(
    request: Request,
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    questions = build_mini_check(db, topic_id=topic.id, student_id=user.id)
    if not questions:
        flash_message(request, "warning", f"Chủ đề {topic.code} hiện chưa có câu hỏi để tạo bài Mini-Check.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    question_cards = _build_question_view_models(db, user.id, questions, topics_map={topic.id: topic})
    return templates.TemplateResponse(
        request=request,
        name="assessments/diagnostic_test.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "assessment_mode": "mini_check",
            "diagnostic_completed": False,
            "topic_breakdown": [],
            "theory_count": sum(1 for q in questions if q.skill_dimension != "code"),
            "code_count": sum(1 for q in questions if q.skill_dimension == "code"),
            "selected_qids_csv": ",".join(str(q.id) for q in questions),
            "question_cards": question_cards,
            "quiz_result": None,
            "course_profile": None,
            "topic_profile": None,
            "starting_point": None,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/courses/{course_id}/topics/{topic_id}/mini-check")
async def submit_topic_mini_check(
    request: Request,
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    form_data = await request.form()
    selected_qids = _parse_selected_qids(form_data.get("selected_qids"))

    all_topic_qids = [row[0] for row in db.query(Question.id).filter(Question.topic_id == topic.id).all()]
    if not all_topic_qids:
        flash_message(request, "warning", f"Chủ đề {topic.code} chưa có câu hỏi để chấm Mini-Check.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    answers_by_qid = {
        qid: (str(form_data.get(f"q_{qid}")) if form_data.get(f"q_{qid}") is not None else "")
        for qid in all_topic_qids
    }

    mc_out = submit_mini_check(
        db=db,
        student_id=user.id,
        course_id=course.id,
        topic_id=topic.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=selected_qids or None,
    )
    quiz_result = mc_out["quiz_result"]
    graded_qids = [item["question_id"] for item in quiz_result["item_results"]]
    q_objs_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(graded_qids)).all()}
    ordered_questions = [q_objs_map[qid] for qid in graded_qids if qid in q_objs_map]

    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}
    question_cards = _build_question_view_models(
        db,
        user.id,
        ordered_questions,
        result_by_qid=result_by_qid,
        topics_map={topic.id: topic},
    )

    return templates.TemplateResponse(
        request=request,
        name="assessments/diagnostic_test.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "assessment_mode": "mini_check",
            "diagnostic_completed": False,
            "topic_breakdown": [],
            "theory_count": sum(1 for q in ordered_questions if q.skill_dimension != "code"),
            "code_count": sum(1 for q in ordered_questions if q.skill_dimension == "code"),
            "selected_qids_csv": ",".join(str(q.id) for q in ordered_questions),
            "question_cards": question_cards,
            "quiz_result": quiz_result,
            "course_profile": mc_out["course_profile"],
            "topic_profile": mc_out["topic_profile"],
            "starting_point": None,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


# ---------------------------------------------------------------------------
# 3. Topic Quiz (4 dạng gắn 5 loại lỗi + cập nhật Mastery & DAG Gap)
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/topics/{topic_id}/quiz")
def topic_quiz_page(
    request: Request,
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
    question_cards = _build_question_view_models(db, user.id, questions, topics_map={topic.id: topic})
    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)

    return templates.TemplateResponse(
        request=request,
        name="assessments/topic_quiz.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "question_cards": question_cards,
            "coding_exercises": exercises,
            "quiz_result": None,
            "topic_profile": course_profile["topics"].get(topic.id),
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/courses/{course_id}/topics/{topic_id}/quiz")
async def submit_topic_quiz(
    request: Request,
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
    if not questions:
        flash_message(request, "warning", "Chủ đề này chưa có câu hỏi trắc nghiệm để chấm điểm.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    form_data = await request.form()
    answers_by_qid: dict[int, Optional[str]] = {}
    for q in questions:
        val = form_data.get(f"q_{q.id}")
        answers_by_qid[q.id] = str(val) if val is not None else ""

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
    question_cards = _build_question_view_models(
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

    return templates.TemplateResponse(
        request=request,
        name="assessments/topic_quiz.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "question_cards": question_cards,
            "coding_exercises": exercises,
            "quiz_result": quiz_result,
            "topic_profile": course_profile["topics"].get(topic.id),
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


# ---------------------------------------------------------------------------
# 4. Thực hành Gõ Code chia 2 cột kiểu CodeLearn + API Hồ sơ Năng lực JSON
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/topics/{topic_id}/coding")
def topic_coding_entry(
    request: Request,
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    first_exercise = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic.id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .first()
    )
    if not first_exercise:
        flash_message(request, "info", f"Chủ đề {topic.code} hiện chưa có bài tập thực hành gõ code.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)
    return RedirectResponse(
        url=f"/courses/{course.id}/topics/{topic.id}/coding/{first_exercise.id}",
        status_code=303,
    )


@router.get("/courses/{course_id}/topics/{topic_id}/coding/{exercise_id}")
def coding_lab_page(
    request: Request,
    course_id: int,
    topic_id: int,
    exercise_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    exercise = db.get(CodingExercise, exercise_id)
    if not exercise or exercise.topic_id != topic.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy bài tập gõ code thuộc chủ đề này.",
        )

    sibling_exercises = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic.id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    )
    ordered_cases = sorted(exercise.test_cases, key=lambda tc: (tc.order_index, tc.id))
    sample_cases = [tc for tc in ordered_cases if not tc.is_hidden]
    hidden_count = sum(1 for tc in ordered_cases if tc.is_hidden)

    state = (
        db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == user.id,
            StudentItemState.exercise_id == exercise.id,
        )
        .first()
    )
    initial_code = (
        state.last_submitted_answer
        if (state and state.last_submitted_answer)
        else (exercise.starter_code or "")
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

    lab_config = {
        "exerciseId": exercise.id,
        "courseId": course.id,
        "topicId": topic.id,
        "timeLimitSec": exercise.time_limit_sec,
        "starterCode": exercise.starter_code or "",
    }

    return templates.TemplateResponse(
        request=request,
        name="assessments/coding_lab.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "exercise": exercise,
            "difficulty_label": DIFFICULTY_LABELS.get(exercise.difficulty_weight, f"w={exercise.difficulty_weight}"),
            "primary_error_short": ERROR_TYPE_SHORT_LABELS.get(
                exercise.primary_error_type, exercise.primary_error_type
            ),
            "sibling_exercises": sibling_exercises,
            "sibling_states": sibling_states,
            "sample_cases": sample_cases,
            "hidden_count": hidden_count,
            "total_cases": len(ordered_cases),
            "state": state,
            "initial_code": initial_code,
            "lab_config": lab_config,
            "flashes": pop_flashes(request),
        },
    )


@router.get("/api/coding/{exercise_id}/test-suite")
def get_coding_test_suite_api(
    exercise_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Cung cấp danh sách Test Cases cho Pyodide Web Worker thực thi trên trình duyệt.
    - Test Case mẫu (`is_hidden=False`): trả kèm `expected_output` để chạy thử client-side.
    - Test Case ẩn (`is_hidden=True`): TUYỆT ĐỐI KHÔNG gửi `expected_output` xuống trình duyệt.
    """
    exercise = db.get(CodingExercise, exercise_id)
    if not exercise:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bài tập code.")
    topic = db.get(Topic, exercise.topic_id)
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy chủ đề của bài tập.")
    _get_readable_course(topic.course_id, user, db)

    ordered_cases = sorted(exercise.test_cases, key=lambda tc: (tc.order_index, tc.id))
    payload_cases: list[dict[str, Any]] = []
    for tc in ordered_cases:
        entry: dict[str, Any] = {
            "id": tc.id,
            "order_index": tc.order_index,
            "description": tc.description,
            "is_hidden": tc.is_hidden,
            "input_data": tc.input_data,
        }
        if not tc.is_hidden:
            entry["expected_output"] = normalize_code_output(tc.expected_output)
        payload_cases.append(entry)

    return {
        "exercise_id": exercise.id,
        "time_limit_sec": exercise.time_limit_sec,
        "test_cases": payload_cases,
    }


@router.post("/api/coding/{exercise_id}/submit")
def submit_coding_exercise_api(
    exercise_id: int,
    payload: CodingSubmitPayload,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Nhận mã nguồn và đầu ra thực thi từ Pyodide Web Worker, phân tích cây AST tĩnh,
    đối chiếu `expected_output` của cả Test Cases mẫu & ẩn trên máy chủ, cập nhật `e_p`
    và tự động chụp `MasterySnapshot` + chẩn đoán lỗ hổng DAG.
    """
    exercise = db.get(CodingExercise, exercise_id)
    if not exercise:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bài tập code.")
    topic = db.get(Topic, exercise.topic_id)
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy chủ đề.")
    course = _get_readable_course(topic.course_id, user, db)

    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    record_attempt = user.role in ("student", "admin")
    result = grade_coding_submission(
        db=db,
        student_id=user.id,
        course_id=course.id,
        exercise=exercise,
        submitted_code=payload.code,
        execution_results=payload.execution_results,
        record_attempt=record_attempt,
    )
    return result


@router.get("/api/courses/{course_id}/mastery-profile")
def get_course_mastery_profile_api(
    course_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """API trả về toàn bộ Hồ sơ Năng lực Kép M_th, M_code, C(t), M(t) và Chẩn đoán Lỗ hổng DAG của khóa học."""
    course = _get_readable_course(course_id, user, db)
    enrollment = (
        db.query(CourseEnrollment)
        .filter(CourseEnrollment.student_id == user.id, CourseEnrollment.course_id == course.id)
        .first()
    )
    profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)

    serialized_topics = []
    for item in sorted(profile["topics"].values(), key=lambda x: x["gap"]["topo_rank"]):
        t = item["topic"]
        serialized_topics.append(
            {
                "topic_id": t.id,
                "code": t.code,
                "title": t.title,
                "mastery": item["mastery"],
                "gap": item["gap"],
                "root_gap_topic": item["root_gap_topic"],
                "mini_check_targets": item["mini_check_targets"],
            }
        )

    return {
        "course_id": course.id,
        "course_code": course.code,
        "diagnostic_completed": bool(enrollment and enrollment.diagnostic_completed),
        "thresholds": profile["thresholds"],
        "summary": profile["summary"],
        "topics": serialized_topics,
    }


# ---------------------------------------------------------------------------
# 5. Chặng 5: API Recommendation Engine, Re-assessment, Smart Practice & Sổ tay Lỗi sai
# ---------------------------------------------------------------------------
@router.get("/api/courses/{course_id}/recommendations")
def get_course_recommendations_api(
    course_id: int,
    limit: int = Query(default=3, ge=1, le=20),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """API JSON trả về Top-3 đề xuất lộ trình học tập có giải thích xếp hạng theo PS(t) 4 tầng."""
    course = _get_readable_course(course_id, user, db)
    return generate_course_recommendations(db, student_id=user.id, course_id=course.id, limit=limit)


@router.get("/courses/{course_id}/topics/{topic_id}/reassessment")
def topic_reassessment_page(
    request: Request,
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    pkg = build_reassessment_package(db, student_id=user.id, topic_id=topic.id)
    if not pkg["questions"] and not pkg["unseen_exercises"] and not pkg["fallback_exercises"]:
        flash_message(request, "warning", f"Chủ đề {topic.code} chưa có câu hỏi hoặc bài tập code để làm Re-assessment.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    question_cards = _build_question_view_models(db, user.id, pkg["questions"], topics_map={topic.id: topic})
    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)

    return templates.TemplateResponse(
        request=request,
        name="assessments/practice_mode.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "practice_mode": "reassessment",
            "package": pkg,
            "selected_qids_csv": ",".join(str(q.id) for q in pkg["questions"]),
            "question_cards": question_cards,
            "quiz_result": None,
            "topic_profile": course_profile["topics"].get(topic.id),
            "recommendations": None,
            "error_types": ERROR_TYPES,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/courses/{course_id}/topics/{topic_id}/reassessment")
async def submit_topic_reassessment(
    request: Request,
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    form_data = await request.form()
    selected_qids = _parse_selected_qids(form_data.get("selected_qids"))

    all_topic_qids = [row[0] for row in db.query(Question.id).filter(Question.topic_id == topic.id).all()]
    if not all_topic_qids:
        flash_message(request, "warning", f"Chủ đề {topic.code} chưa có câu hỏi để chấm Re-assessment.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    answers_by_qid = {
        qid: (str(form_data.get(f"q_{qid}")) if form_data.get(f"q_{qid}") is not None else "")
        for qid in all_topic_qids
    }

    out = submit_reassessment_attempt(
        db=db,
        student_id=user.id,
        course_id=course.id,
        topic_id=topic.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=selected_qids or None,
    )
    quiz_result = out["quiz_result"]
    graded_qids = [item["question_id"] for item in quiz_result["item_results"]]
    q_objs_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(graded_qids)).all()}
    ordered_questions = [q_objs_map[qid] for qid in graded_qids if qid in q_objs_map]
    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}

    question_cards = _build_question_view_models(
        db,
        user.id,
        ordered_questions,
        result_by_qid=result_by_qid,
        topics_map={topic.id: topic},
    )
    pkg = build_reassessment_package(db, student_id=user.id, topic_id=topic.id)

    return templates.TemplateResponse(
        request=request,
        name="assessments/practice_mode.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "practice_mode": "reassessment",
            "package": pkg,
            "selected_qids_csv": ",".join(str(q.id) for q in ordered_questions),
            "question_cards": question_cards,
            "quiz_result": quiz_result,
            "topic_profile": out["topic_profile"],
            "recommendations": out["recommendations"],
            "error_types": ERROR_TYPES,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.get("/courses/{course_id}/topics/{topic_id}/smart-practice")
def topic_smart_practice_page(
    request: Request,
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
    if not pkg["questions"] and not pkg["recommended_exercises"]:
        flash_message(request, "warning", f"Chủ đề {topic.code} chưa có câu hỏi để tạo gói Smart Practice.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    question_cards = _build_question_view_models(db, user.id, pkg["questions"], topics_map={topic.id: topic})
    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)

    return templates.TemplateResponse(
        request=request,
        name="assessments/practice_mode.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "practice_mode": "smart_practice",
            "package": pkg,
            "selected_qids_csv": ",".join(str(q.id) for q in pkg["questions"]),
            "question_cards": question_cards,
            "quiz_result": None,
            "topic_profile": course_profile["topics"].get(topic.id),
            "recommendations": None,
            "error_types": ERROR_TYPES,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/courses/{course_id}/topics/{topic_id}/smart-practice")
async def submit_topic_smart_practice(
    request: Request,
    course_id: int,
    topic_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course, topic = _get_topic_in_readable_course(course_id, topic_id, user, db)
    if user.role == "student":
        ensure_student_enrollment(db, student_id=user.id, course_id=course.id)

    form_data = await request.form()
    selected_qids = _parse_selected_qids(form_data.get("selected_qids"))
    raw_err = str(form_data.get("target_error_type") or "").strip()
    clean_err = raw_err if raw_err in ERROR_TYPES else None

    all_topic_qids = [row[0] for row in db.query(Question.id).filter(Question.topic_id == topic.id).all()]
    if not all_topic_qids:
        flash_message(request, "warning", f"Chủ đề {topic.code} chưa có câu hỏi để chấm Smart Practice.")
        return RedirectResponse(url=f"/courses/{course.id}", status_code=303)

    answers_by_qid = {
        qid: (str(form_data.get(f"q_{qid}")) if form_data.get(f"q_{qid}") is not None else "")
        for qid in all_topic_qids
    }

    out = submit_smart_practice_attempt(
        db=db,
        student_id=user.id,
        course_id=course.id,
        topic_id=topic.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=selected_qids or None,
        target_error_type=clean_err,
    )
    quiz_result = out["quiz_result"]
    graded_qids = [item["question_id"] for item in quiz_result["item_results"]]
    q_objs_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(graded_qids)).all()}
    ordered_questions = [q_objs_map[qid] for qid in graded_qids if qid in q_objs_map]
    result_by_qid = {item["question_id"]: item for item in quiz_result["item_results"]}

    question_cards = _build_question_view_models(
        db,
        user.id,
        ordered_questions,
        result_by_qid=result_by_qid,
        topics_map={topic.id: topic},
    )
    pkg = build_smart_practice_package(
        db,
        student_id=user.id,
        topic_id=topic.id,
        target_error_type=clean_err,
    )

    return templates.TemplateResponse(
        request=request,
        name="assessments/practice_mode.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "practice_mode": "smart_practice",
            "package": pkg,
            "selected_qids_csv": ",".join(str(q.id) for q in ordered_questions),
            "question_cards": question_cards,
            "quiz_result": quiz_result,
            "topic_profile": out["topic_profile"],
            "recommendations": out["recommendations"],
            "error_types": ERROR_TYPES,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.get("/student/error-notebook")
def student_error_notebook_page(
    request: Request,
    course_id: Optional[str] = Query(default=None),
    error_type: Optional[str] = Query(default=None),
    item_type: Optional[str] = Query(default=None),
    leitner_box: Optional[str] = Query(default=None),
    due_only: Optional[str] = Query(default=None),
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    parsed_course_id: Optional[int] = None
    if course_id is not None and str(course_id).strip().isdigit():
        parsed_course_id = int(str(course_id).strip())

    parsed_box: Optional[int] = None
    if leitner_box is not None and str(leitner_box).strip().isdigit():
        b_val = int(str(leitner_box).strip())
        if b_val in LEITNER_BOXES:
            parsed_box = b_val

    is_due_only = str(due_only or "").strip().lower() in ("1", "true", "yes", "on")
    clean_error = error_type if error_type in ERROR_TYPES else None
    clean_item = item_type if item_type in ("question", "coding_exercise") else None

    notebook = get_student_error_notebook(
        db=db,
        student_id=student.id,
        course_id=parsed_course_id,
        error_type=clean_error,
        item_type=clean_item,
        leitner_box=parsed_box,
        due_only=is_due_only,
    )

    return templates.TemplateResponse(
        request=request,
        name="student/error_notebook.html",
        context={
            "user": student,
            "notebook": notebook,
            "error_types": ERROR_TYPES,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "leitner_box_labels": LEITNER_BOX_LABELS,
            "leitner_box_badges": LEITNER_BOX_BADGES,
            "leitner_intervals": LEITNER_INTERVAL_DAYS,
            "flashes": pop_flashes(request),
        },
    )


@router.get("/student/leitner-review")
def student_leitner_review_page(
    request: Request,
    course_id: Optional[str] = Query(default=None),
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    parsed_course_id: Optional[int] = None
    if course_id is not None and str(course_id).strip().isdigit():
        parsed_course_id = int(str(course_id).strip())

    session_pkg = build_leitner_review_session(
        db=db,
        student_id=student.id,
        course_id=parsed_course_id,
    )
    question_cards = _build_question_view_models(
        db=db,
        user_id=student.id,
        questions=session_pkg["questions"],
        topics_map=session_pkg["topics_map"],
    )

    return templates.TemplateResponse(
        request=request,
        name="student/leitner_review.html",
        context={
            "user": student,
            "session_pkg": session_pkg,
            "selected_qids_csv": ",".join(str(q.id) for q in session_pkg["questions"]),
            "question_cards": question_cards,
            "review_result": None,
            "leitner_box_labels": LEITNER_BOX_LABELS,
            "leitner_box_badges": LEITNER_BOX_BADGES,
            "leitner_intervals": LEITNER_INTERVAL_DAYS,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/student/leitner-review")
async def submit_student_leitner_review(
    request: Request,
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    form_data = await request.form()
    raw_course_id = form_data.get("course_id")
    parsed_course_id: Optional[int] = None
    if raw_course_id is not None and str(raw_course_id).strip().isdigit():
        parsed_course_id = int(str(raw_course_id).strip())

    selected_qids = _parse_selected_qids(form_data.get("selected_qids"))
    if not selected_qids:
        for key in form_data.keys():
            if str(key).startswith("q_") and str(key)[2:].isdigit():
                selected_qids.append(int(str(key)[2:]))

    if not selected_qids:
        preview_pkg = build_leitner_review_session(db=db, student_id=student.id, course_id=parsed_course_id)
        selected_qids = [q.id for q in preview_pkg["questions"]]

    if not selected_qids:
        flash_message(request, "info", "Hiện không có câu hỏi trắc nghiệm nào đến hạn ôn tập Leitner hôm nay.")
        return RedirectResponse(url="/student/leitner-review", status_code=303)

    answers_by_qid: dict[int, Optional[str]] = {}
    for qid in selected_qids:
        val = form_data.get(f"q_{qid}")
        answers_by_qid[qid] = str(val) if val is not None else ""

    review_result = submit_leitner_review_session(
        db=db,
        student_id=student.id,
        answers_by_qid=answers_by_qid,
        selected_question_ids=selected_qids,
        course_id=parsed_course_id,
    )

    result_by_qid = {item["question_id"]: item for item in review_result["item_results"]}
    question_cards = _build_question_view_models(
        db=db,
        user_id=student.id,
        questions=review_result["ordered_questions"],
        result_by_qid=result_by_qid,
        topics_map=review_result["topics_map"],
    )
    refreshed_pkg = build_leitner_review_session(
        db=db,
        student_id=student.id,
        course_id=parsed_course_id,
    )

    return templates.TemplateResponse(
        request=request,
        name="student/leitner_review.html",
        context={
            "user": student,
            "session_pkg": refreshed_pkg,
            "selected_qids_csv": ",".join(str(q.id) for q in review_result["ordered_questions"]),
            "question_cards": question_cards,
            "review_result": review_result,
            "leitner_box_labels": LEITNER_BOX_LABELS,
            "leitner_box_badges": LEITNER_BOX_BADGES,
            "leitner_intervals": LEITNER_INTERVAL_DAYS,
            "error_type_labels": ERROR_TYPE_LABELS,
            "error_type_short": ERROR_TYPE_SHORT_LABELS,
            "flashes": pop_flashes(request),
        },
    )
