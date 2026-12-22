from pathlib import Path
from typing import Any, Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    CodingExercise,
    Course,
    CourseEnrollment,
    Lesson,
    MasterySnapshot,
    Question,
    StudentItemState,
    Topic,
    TopicPrerequisite,
    User,
)
from app.routers.instructor import build_course_mermaid_dag
from app.security import flash_message, get_current_user, pop_flashes, require_roles
from app.services.dag_validator import topological_sort
from app.services.gap_detector import analyze_student_course_gaps
from app.services.progress_service import (
    ensure_student_enrollment,
    get_course_progress,
    get_topic_progress,
    set_lesson_completion,
)
from app.services.recommendation_engine import generate_course_recommendations

router = APIRouter(prefix="/courses", tags=["learning"])
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


def _get_readable_course(course_id: int, user: User, db: Session) -> Course:
    course = db.get(Course, course_id)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy khóa học.")
    if not course.is_published:
        is_owner = user.role == "instructor" and course.instructor_id == user.id
        if user.role != "admin" and not is_owner:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Khóa học này đang ở chế độ bản nháp và chưa mở cho sinh viên.",
            )
    return course


def _build_ordered_course_curriculum(db: Session, course: Course) -> dict[str, Any]:
    all_courses_map = {c.id: c for c in db.query(Course).all()}
    all_topics = db.query(Topic).order_by(Topic.course_id.asc(), Topic.order_index.asc(), Topic.id.asc()).all()
    all_topics_map = {t.id: t for t in all_topics}
    all_prereq_rows = db.query(TopicPrerequisite).all()

    course_topics = [t for t in all_topics if t.course_id == course.id]
    course_topic_ids = {t.id for t in course_topics}

    internal_edges = [
        (r.prerequisite_topic_id, r.topic_id)
        for r in all_prereq_rows
        if r.prerequisite_topic_id in course_topic_ids and r.topic_id in course_topic_ids
    ]
    incoming_prereq_rows = [r for r in all_prereq_rows if r.topic_id in course_topic_ids]

    ordered_ids = topological_sort(
        nodes=course_topic_ids,
        edges=internal_edges,
        priority_key=lambda tid: (all_topics_map[tid].order_index, tid),
    )
    ordered_topics = [all_topics_map[tid] for tid in ordered_ids]

    rank_by_topic_id = {t.id: idx for idx, t in enumerate(ordered_topics, start=1)}
    prereq_labels_by_topic: dict[int, list[dict[str, Any]]] = {t.id: [] for t in ordered_topics}
    for r in incoming_prereq_rows:
        src = all_topics_map.get(r.prerequisite_topic_id)
        if src:
            src_course = all_courses_map.get(src.course_id)
            is_ext = src.course_id != course.id
            lbl = f"{src_course.code}:{src.code}" if (is_ext and src_course) else src.code
            prereq_labels_by_topic[r.topic_id].append(
                {
                    "topic_id": src.id,
                    "code_label": lbl,
                    "title": src.title,
                    "topo_rank": rank_by_topic_id.get(src.id),
                    "course_id": src.course_id,
                    "course_code": src_course.code if src_course else None,
                    "course_title": src_course.title if src_course else None,
                    "is_external": is_ext,
                }
            )

    lessons_by_topic: dict[int, list[Lesson]] = {}
    flat_lessons: list[Lesson] = []
    for t in ordered_topics:
        t_lessons = (
            db.query(Lesson)
            .filter(Lesson.topic_id == t.id)
            .order_by(Lesson.order_index.asc(), Lesson.id.asc())
            .all()
        )
        lessons_by_topic[t.id] = t_lessons
        flat_lessons.extend(t_lessons)

    mermaid_dag = build_course_mermaid_dag(
        course=course,
        ordered_topics=ordered_topics,
        incoming_prereq_rows=incoming_prereq_rows,
        all_topics_map=all_topics_map,
        all_courses_map=all_courses_map,
    )

    return {
        "ordered_topics": ordered_topics,
        "prereq_labels_by_topic": prereq_labels_by_topic,
        "lessons_by_topic": lessons_by_topic,
        "flat_lessons": flat_lessons,
        "mermaid_dag": mermaid_dag,
    }


@router.post("/{course_id}/enroll")
def enroll_course(
    request: Request,
    course_id: int,
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, student, db)
    ensure_student_enrollment(db, student_id=student.id, course_id=course.id)
    flash_message(request, "success", f"Bạn đã ghi danh vào khóa học '{course.code} – {course.title}'.")
    return RedirectResponse(url=f"/courses/{course.id}", status_code=303)


@router.get("/{course_id}")
def course_roadmap_page(
    request: Request,
    course_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, user, db)
    curriculum = _build_ordered_course_curriculum(db, course)
    progress = get_course_progress(db, student_id=user.id, course_id=course.id)

    enrollment = (
        db.query(CourseEnrollment)
        .filter(CourseEnrollment.student_id == user.id, CourseEnrollment.course_id == course.id)
        .first()
    )

    # Tra bản chụp năng lực gần nhất (nếu có) để hiển thị rõ P(t) tách biệt M(t)
    latest_snapshots: dict[int, MasterySnapshot] = {}
    questions_by_topic: dict[int, list[Question]] = {}
    exercises_by_topic: dict[int, list[CodingExercise]] = {}
    solved_q_ids: set[int] = set()
    solved_ex_ids: set[int] = set()

    topic_ids = [t.id for t in curriculum["ordered_topics"]]
    if topic_ids:
        snaps = (
            db.query(MasterySnapshot)
            .filter(MasterySnapshot.student_id == user.id, MasterySnapshot.topic_id.in_(topic_ids))
            .order_by(MasterySnapshot.recorded_at.asc(), MasterySnapshot.id.asc())
            .all()
        )
        for s in snaps:
            latest_snapshots[s.topic_id] = s

        for q in (
            db.query(Question)
            .filter(Question.topic_id.in_(topic_ids))
            .order_by(Question.difficulty_weight.asc(), Question.id.asc())
            .all()
        ):
            questions_by_topic.setdefault(q.topic_id, []).append(q)

        for ex in (
            db.query(CodingExercise)
            .filter(CodingExercise.topic_id.in_(topic_ids))
            .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
            .all()
        ):
            exercises_by_topic.setdefault(ex.topic_id, []).append(ex)

        for st in (
            db.query(StudentItemState)
            .filter(
                StudentItemState.student_id == user.id,
                StudentItemState.topic_id.in_(topic_ids),
                StudentItemState.last_is_correct.is_(True),
            )
            .all()
        ):
            if st.question_id is not None:
                solved_q_ids.add(st.question_id)
            if st.exercise_id is not None:
                solved_ex_ids.add(st.exercise_id)

    # Tìm bài học đầu tiên chưa hoàn thành để gợi ý "Tiếp tục đọc"
    completed_ids = progress["completed_lesson_ids"]
    resume_lesson: Optional[Lesson] = None
    for l in curriculum["flat_lessons"]:
        if l.id not in completed_ids:
            resume_lesson = l
            break
    if resume_lesson is None and curriculum["flat_lessons"]:
        resume_lesson = curriculum["flat_lessons"][0]

    topic_cards: list[dict[str, Any]] = []
    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)
    topic_profiles = course_profile["topics"]
    recommendations = generate_course_recommendations(
        db,
        student_id=user.id,
        course_id=course.id,
        limit=3,
        course_profile=course_profile,
    )

    for rank, t in enumerate(curriculum["ordered_topics"], start=1):
        t_prog = progress["topics"].get(t.id, {"done_count": 0, "total_count": 0, "progress_p": 0.0})
        t_questions = questions_by_topic.get(t.id, [])
        t_exercises = exercises_by_topic.get(t.id, [])
        t_diag = topic_profiles.get(t.id)
        topic_cards.append(
            {
                "topo_rank": rank,
                "topic": t,
                "prerequisites": curriculum["prereq_labels_by_topic"].get(t.id, []),
                "lessons": curriculum["lessons_by_topic"].get(t.id, []),
                "question_count": len(t_questions),
                "solved_question_count": sum(1 for q in t_questions if q.id in solved_q_ids),
                "coding_exercises": t_exercises,
                "solved_exercise_count": sum(1 for ex in t_exercises if ex.id in solved_ex_ids),
                "solved_exercise_ids": solved_ex_ids,
                "done_count": t_prog["done_count"],
                "total_count": t_prog["total_count"],
                "progress_p": t_prog["progress_p"],
                "snapshot": latest_snapshots.get(t.id),
                "mastery": t_diag["mastery"] if t_diag else None,
                "gap": t_diag["gap"] if t_diag else None,
                "root_gap_topic": t_diag["root_gap_topic"] if t_diag else None,
                "mini_check_targets": t_diag["mini_check_targets"] if t_diag else [],
            }
        )

    return templates.TemplateResponse(
        request=request,
        name="courses/roadmap.html",
        context={
            "user": user,
            "course": course,
            "is_enrolled": enrollment is not None,
            "diagnostic_completed": bool(enrollment and enrollment.diagnostic_completed),
            "course_progress": progress,
            "course_gap_summary": course_profile["summary"],
            "mastery_thresholds": course_profile["thresholds"],
            "recommendations": recommendations,
            "completed_lesson_ids": completed_ids,
            "topic_cards": topic_cards,
            "resume_lesson": resume_lesson,
            "mermaid_dag": curriculum["mermaid_dag"],
            "flashes": pop_flashes(request),
        },
    )


@router.get("/{course_id}/lessons/{lesson_id}")
def lesson_reader_page(
    request: Request,
    course_id: int,
    lesson_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, user, db)
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bài giảng.")

    topic = db.get(Topic, lesson.topic_id)
    if not topic or topic.course_id != course.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bài giảng không thuộc khóa học này.")

    curriculum = _build_ordered_course_curriculum(db, course)
    progress = get_course_progress(db, student_id=user.id, course_id=course.id)
    completed_ids = progress["completed_lesson_ids"]

    flat_lessons = curriculum["flat_lessons"]
    prev_lesson: Optional[Lesson] = None
    next_lesson: Optional[Lesson] = None
    for idx, item in enumerate(flat_lessons):
        if item.id == lesson.id:
            if idx > 0:
                prev_lesson = flat_lessons[idx - 1]
            if idx + 1 < len(flat_lessons):
                next_lesson = flat_lessons[idx + 1]
            break

    topic_prog = progress["topics"].get(topic.id, {"done_count": 0, "total_count": 0, "progress_p": 0.0})
    topic_question_count = db.query(Question).filter(Question.topic_id == topic.id).count()
    topic_exercise_count = db.query(CodingExercise).filter(CodingExercise.topic_id == topic.id).count()

    return templates.TemplateResponse(
        request=request,
        name="courses/lesson_reader.html",
        context={
            "user": user,
            "course": course,
            "topic": topic,
            "lesson": lesson,
            "is_completed": lesson.id in completed_ids,
            "topic_progress": topic_prog,
            "topic_question_count": topic_question_count,
            "topic_exercise_count": topic_exercise_count,
            "course_progress": progress,
            "ordered_topics": curriculum["ordered_topics"],
            "lessons_by_topic": curriculum["lessons_by_topic"],
            "completed_lesson_ids": completed_ids,
            "prev_lesson": prev_lesson,
            "next_lesson": next_lesson,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/{course_id}/lessons/{lesson_id}/progress")
def update_lesson_progress_submit(
    request: Request,
    course_id: int,
    lesson_id: int,
    completed: str = Form("1"),
    go_next: str = Form("0"),
    user: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, user, db)
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bài giảng.")

    topic = db.get(Topic, lesson.topic_id)
    if not topic or topic.course_id != course.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bài giảng không thuộc khóa học này.")

    ensure_student_enrollment(db, student_id=user.id, course_id=course.id)
    is_done = completed == "1"
    set_lesson_completion(db, student_id=user.id, lesson_id=lesson.id, is_completed=is_done)

    t_prog = get_topic_progress(db, student_id=user.id, topic_id=topic.id)
    if is_done:
        flash_message(
            request,
            "success",
            (
                f"Đã hoàn thành '{lesson.title}'! "
                f"Tiến độ đọc bài chủ đề {topic.code} hiện đạt P({topic.code}) = {t_prog['progress_p']}% "
                f"({t_prog['done_count']}/{t_prog['total_count']} bài)."
            ),
        )
    else:
        flash_message(
            request,
            "info",
            f"Đã bỏ đánh dấu hoàn thành bài '{lesson.title}'. Tiến độ P({topic.code}) = {t_prog['progress_p']}%.",
        )

    if go_next == "1" and is_done:
        curriculum = _build_ordered_course_curriculum(db, course)
        flat_lessons = curriculum["flat_lessons"]
        for idx, item in enumerate(flat_lessons):
            if item.id == lesson.id and idx + 1 < len(flat_lessons):
                nxt = flat_lessons[idx + 1]
                return RedirectResponse(url=f"/courses/{course.id}/lessons/{nxt.id}", status_code=303)

    return RedirectResponse(url=f"/courses/{course.id}/lessons/{lesson.id}", status_code=303)
