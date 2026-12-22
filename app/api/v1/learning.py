from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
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
from app.routers.learning import _build_ordered_course_curriculum, _get_readable_course
from app.schemas.learning import (
    EnrollCourseResponse,
    LessonProgressRequest,
    LessonProgressResponse,
)
from app.security import get_current_user, require_roles
from app.services.analytics_service import get_student_analytics, resolve_topic_map_color
from app.services.gap_detector import analyze_student_course_gaps
from app.services.progress_service import (
    ensure_student_enrollment,
    estimate_study_time_breakdown,
    get_course_progress,
    get_topic_progress,
    set_lesson_completion,
)
from app.services.recommendation_engine import generate_course_recommendations

router = APIRouter(tags=["api-v1-learning"])


def _serialize_course_card(
    course: Course,
    instructor_name: str,
    is_enrolled: bool,
    diagnostic_completed: bool,
    gap_summary: Optional[dict[str, Any]],
    prog: dict[str, Any],
    question_count: int = 0,
    exercise_count: int = 0,
    estimated_minutes: int = 0,
    study_time: Optional[dict[str, Any]] = None,
    core_topic_count: int = 0,
    optional_topic_count: int = 0,
) -> dict[str, Any]:
    return {
        "id": course.id,
        "code": course.code,
        "title": course.title,
        "description": course.description,
        "is_published": course.is_published,
        "instructor_id": course.instructor_id,
        "instructor_name": instructor_name,
        "is_enrolled": is_enrolled,
        "diagnostic_completed": diagnostic_completed,
        "gap_summary": gap_summary,
        "topic_count": len(prog["topics"]),
        "core_topic_count": core_topic_count,
        "optional_topic_count": optional_topic_count,
        "done_lessons": prog["course_done_lessons"],
        "total_lessons": prog["course_total_lessons"],
        "progress_p": prog["course_progress_p"],
        "question_count": question_count,
        "exercise_count": exercise_count,
        "estimated_minutes": estimated_minutes,
        "study_time": study_time
        or estimate_study_time_breakdown(
            reading_minutes=estimated_minutes,
            exercise_weights=[2] * exercise_count,
            question_count=question_count,
        ),
    }


@router.get("/student/dashboard")
def api_student_dashboard(
    course_id: Optional[int] = Query(default=None),
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    parsed_course_id: Optional[int] = None
    if course_id is not None:
        candidate_course = db.get(Course, course_id)
        if not candidate_course or (not candidate_course.is_published and student.role != "admin"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Không tìm thấy khóa học hoặc khóa học chưa xuất bản.",
            )
        parsed_course_id = course_id

    published_courses = (
        db.query(Course)
        .filter(Course.is_published.is_(True))
        .order_by(Course.id.asc())
        .all()
    )
    enrollments_map = {
        enr.course_id: enr
        for enr in db.query(CourseEnrollment).filter(CourseEnrollment.student_id == student.id).all()
    }
    enrolled_course_ids = set(enrollments_map.keys())
    instructors_map = {
        u.id: u.full_name
        for u in db.query(User).filter(User.role.in_(("instructor", "admin"))).all()
    }

    enrolled_courses: list[dict[str, Any]] = []
    catalog_courses: list[dict[str, Any]] = []
    total_done_lessons = 0
    total_enrolled_lessons = 0
    total_mastered_topics = 0
    total_gap_alerts = 0
    all_dashboard_recs: list[dict[str, Any]] = []

    published_course_ids = [c.id for c in published_courses]
    course_q_counts = (
        {
            cid: int(cnt)
            for cid, cnt in db.query(Topic.course_id, func.count(Question.id))
            .join(Question, Question.topic_id == Topic.id)
            .filter(Topic.course_id.in_(published_course_ids))
            .group_by(Topic.course_id)
            .all()
        }
        if published_course_ids
        else {}
    )
    course_ex_counts = (
        {
            cid: int(cnt)
            for cid, cnt in db.query(Topic.course_id, func.count(CodingExercise.id))
            .join(CodingExercise, CodingExercise.topic_id == Topic.id)
            .filter(Topic.course_id.in_(published_course_ids))
            .group_by(Topic.course_id)
            .all()
        }
        if published_course_ids
        else {}
    )
    course_est_mins = (
        {
            cid: int(mins or 0)
            for cid, mins in db.query(
                Topic.course_id,
                func.sum(func.coalesce(Lesson.estimated_minutes, 10)),
            )
            .join(Lesson, Lesson.topic_id == Topic.id)
            .filter(Topic.course_id.in_(published_course_ids))
            .group_by(Topic.course_id)
            .all()
        }
        if published_course_ids
        else {}
    )
    course_ex_weights: dict[int, list[int]] = {}
    if published_course_ids:
        for cid, weight in (
            db.query(Topic.course_id, CodingExercise.difficulty_weight)
            .join(CodingExercise, CodingExercise.topic_id == Topic.id)
            .filter(Topic.course_id.in_(published_course_ids))
            .all()
        ):
            course_ex_weights.setdefault(cid, []).append(int(weight or 2))

    course_topic_tiers: dict[int, dict[str, int]] = {}
    if published_course_ids:
        for cid, is_opt in (
            db.query(Topic.course_id, Topic.is_optional)
            .filter(Topic.course_id.in_(published_course_ids))
            .all()
        ):
            bucket = course_topic_tiers.setdefault(cid, {"core": 0, "optional": 0})
            if is_opt:
                bucket["optional"] += 1
            else:
                bucket["core"] += 1

    for c in published_courses:
        prog = get_course_progress(db, student_id=student.id, course_id=c.id)
        is_enrolled = c.id in enrolled_course_ids
        enr_obj = enrollments_map.get(c.id)
        gap_summary = None
        if is_enrolled:
            c_profile = analyze_student_course_gaps(db, student_id=student.id, course_id=c.id)
            gap_summary = c_profile["summary"]
            total_mastered_topics += gap_summary["mastered_count"]
            total_gap_alerts += gap_summary["root_gap_count"] + gap_summary["local_gap_count"]
            c_recs = generate_course_recommendations(
                db,
                student_id=student.id,
                course_id=c.id,
                limit=3,
                course_profile=c_profile,
            )
            all_dashboard_recs.extend(c_recs["top_recommendations"])

        c_q_cnt = course_q_counts.get(c.id, 0)
        c_ex_cnt = course_ex_counts.get(c.id, 0)
        c_est_mins = course_est_mins.get(c.id, 0)
        c_study_time = estimate_study_time_breakdown(
            reading_minutes=c_est_mins,
            exercise_weights=course_ex_weights.get(c.id, []),
            question_count=c_q_cnt,
        )
        c_tiers = course_topic_tiers.get(c.id, {"core": len(prog["topics"]), "optional": 0})

        card = _serialize_course_card(
            course=c,
            instructor_name=instructors_map.get(c.instructor_id, "Giảng viên SmartLearn"),
            is_enrolled=is_enrolled,
            diagnostic_completed=bool(enr_obj and enr_obj.diagnostic_completed),
            gap_summary=gap_summary,
            prog=prog,
            question_count=c_q_cnt,
            exercise_count=c_ex_cnt,
            estimated_minutes=c_est_mins,
            study_time=c_study_time,
            core_topic_count=c_tiers["core"],
            optional_topic_count=c_tiers["optional"],
        )
        if is_enrolled:
            enrolled_courses.append(card)
            total_done_lessons += prog["course_done_lessons"]
            total_enrolled_lessons += prog["course_total_lessons"]
        else:
            catalog_courses.append(card)

    overall_p = (
        round((total_done_lessons / total_enrolled_lessons) * 100.0, 2)
        if total_enrolled_lessons > 0
        else 0.0
    )

    dedup_recs: dict[tuple[int, str], dict[str, Any]] = {}
    for rec in all_dashboard_recs:
        key = (rec["topic_id"], rec["category"])
        if key not in dedup_recs or rec["priority_score"] > dedup_recs[key]["priority_score"]:
            dedup_recs[key] = rec
    top_recommendations = sorted(
        dedup_recs.values(),
        key=lambda r: (-r["priority_score"], r["tier"], r["topo_rank"], r["topic_id"]),
    )[:3]

    item_states = db.query(StudentItemState).filter(StudentItemState.student_id == student.id).all()
    q_states = [st for st in item_states if st.item_type == "question"]
    ex_states = [st for st in item_states if st.item_type == "coding_exercise"]
    error_notebook_count = sum(
        1 for st in item_states if (st.fail_count or 0) > 0 or not st.last_is_correct
    )

    observed_theory_pct = (
        round((sum(st.effective_evidence for st in q_states) / len(q_states)) * 100.0, 1)
        if q_states
        else None
    )
    observed_code_pct = (
        round((sum(st.effective_evidence for st in ex_states) / len(ex_states)) * 100.0, 1)
        if ex_states
        else None
    )

    analytics = get_student_analytics(db=db, student_id=student.id, course_id=parsed_course_id)

    return {
        "selected_course_id": parsed_course_id,
        "kpis": {
            "overall_progress_p": overall_p,
            "total_done_lessons": total_done_lessons,
            "total_enrolled_lessons": total_enrolled_lessons,
            "observed_theory_pct": observed_theory_pct,
            "attempted_questions_count": len(q_states),
            "observed_code_pct": observed_code_pct,
            "attempted_exercises_count": len(ex_states),
            "total_mastered_topics": total_mastered_topics,
            "total_gap_alerts": total_gap_alerts,
            "error_notebook_count": error_notebook_count,
        },
        "enrolled_courses": enrolled_courses,
        "catalog_courses": catalog_courses,
        "top_recommendations": top_recommendations,
        "analytics": analytics,
    }


@router.post("/courses/{course_id}/enroll", response_model=EnrollCourseResponse)
def api_enroll_course(
    course_id: int,
    student: User = Depends(require_roles("student", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_readable_course(course_id, student, db)
    ensure_student_enrollment(db, student_id=student.id, course_id=course.id)
    return EnrollCourseResponse(
        message=f"Bạn đã ghi danh vào khóa học '{course.code} – {course.title}'.",
        course_id=course.id,
        enrolled=True,
    )


@router.get("/courses/{course_id}/roadmap")
def api_course_roadmap(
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

    ordered_topics: list[Topic] = curriculum["ordered_topics"]
    topic_ids = [t.id for t in ordered_topics]

    latest_snapshots: dict[int, MasterySnapshot] = {}
    questions_by_topic: dict[int, list[Question]] = {}
    exercises_by_topic: dict[int, list[CodingExercise]] = {}
    solved_q_ids: set[int] = set()
    solved_ex_ids: set[int] = set()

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

    completed_ids = set(progress["completed_lesson_ids"])
    resume_lesson: Optional[Lesson] = None
    for l_item in curriculum["flat_lessons"]:
        if l_item.id not in completed_ids:
            resume_lesson = l_item
            break
    if resume_lesson is None and curriculum["flat_lessons"]:
        resume_lesson = curriculum["flat_lessons"][0]

    course_profile = analyze_student_course_gaps(db, student_id=user.id, course_id=course.id)
    topic_profiles = course_profile["topics"]
    recommendations = generate_course_recommendations(
        db,
        student_id=user.id,
        course_id=course.id,
        limit=3,
        course_profile=course_profile,
    )

    # Edges cho React Flow DAG
    all_courses_map = {c.id: c for c in db.query(Course).all()}
    all_topics_map = {t.id: t for t in db.query(Topic).all()}
    incoming_rows = (
        db.query(TopicPrerequisite).filter(TopicPrerequisite.topic_id.in_(topic_ids)).all()
        if topic_ids
        else []
    )

    dag_nodes: list[dict[str, Any]] = []
    dag_edges: list[dict[str, Any]] = []
    external_added: set[int] = set()

    topic_cards: list[dict[str, Any]] = []
    course_read_minutes = 0
    course_ex_weights_list: list[int] = []
    course_question_total = 0
    core_topic_count = 0
    optional_topic_count = 0
    for rank, t in enumerate(ordered_topics, start=1):
        t_prog = progress["topics"].get(t.id, {"done_count": 0, "total_count": 0, "progress_p": 0.0})
        t_lessons = curriculum["lessons_by_topic"].get(t.id, [])
        t_questions = questions_by_topic.get(t.id, [])
        t_exercises = exercises_by_topic.get(t.id, [])
        t_read_mins = sum(int(l_item.estimated_minutes or 10) for l_item in t_lessons)
        t_ex_weights = [int(ex.difficulty_weight or 2) for ex in t_exercises]
        t_study_time = estimate_study_time_breakdown(
            reading_minutes=t_read_mins,
            exercise_weights=t_ex_weights,
            question_count=len(t_questions),
        )
        course_read_minutes += t_read_mins
        course_ex_weights_list.extend(t_ex_weights)
        course_question_total += len(t_questions)
        if t.is_optional:
            optional_topic_count += 1
        else:
            core_topic_count += 1

        t_diag = topic_profiles.get(t.id)
        mastery_info = t_diag["mastery"] if t_diag else None
        gap_info = t_diag["gap"] if t_diag else None
        m_status = mastery_info["mastery_status"] if mastery_info else "not_started"
        g_type = gap_info["gap_type"] if gap_info else "none"
        color = resolve_topic_map_color(m_status, g_type)

        dag_nodes.append(
            {
                "id": str(t.id),
                "topic_id": t.id,
                "course_id": course.id,
                "code": t.code,
                "title": t.title,
                "topo_rank": rank,
                "is_external": False,
                "is_optional": bool(t.is_optional),
                "color": color,
                "progress_p": t_prog["progress_p"],
                "effective_m": mastery_info["effective_m"] if mastery_info else 0.0,
                "mastery_status_label": mastery_info["mastery_status_label"] if mastery_info else "Chưa kiểm tra",
            }
        )

        snap = latest_snapshots.get(t.id)
        topic_cards.append(
            {
                "topo_rank": rank,
                "topic": {
                    "id": t.id,
                    "course_id": t.course_id,
                    "code": t.code,
                    "title": t.title,
                    "description": t.description,
                    "order_index": t.order_index,
                    "is_optional": bool(t.is_optional),
                },
                "color": color,
                "prerequisites": curriculum["prereq_labels_by_topic"].get(t.id, []),
                "lessons": [
                    {
                        "id": l_item.id,
                        "title": l_item.title,
                        "estimated_minutes": l_item.estimated_minutes,
                        "order_index": l_item.order_index,
                        "is_completed": l_item.id in completed_ids,
                    }
                    for l_item in t_lessons
                ],
                "study_time": t_study_time,
                "question_count": len(t_questions),
                "solved_question_count": sum(1 for q in t_questions if q.id in solved_q_ids),
                "coding_exercises": [
                    {
                        "id": ex.id,
                        "title": ex.title,
                        "difficulty_weight": ex.difficulty_weight,
                        "is_solved": ex.id in solved_ex_ids,
                    }
                    for ex in t_exercises
                ],
                "solved_exercise_count": sum(1 for ex in t_exercises if ex.id in solved_ex_ids),
                "done_count": t_prog["done_count"],
                "total_count": t_prog["total_count"],
                "progress_p": t_prog["progress_p"],
                "has_snapshot": snap is not None,
                "mastery": mastery_info,
                "gap": gap_info,
                "root_gap_topic": t_diag["root_gap_topic"] if t_diag else None,
                "mini_check_targets": t_diag["mini_check_targets"] if t_diag else [],
            }
        )

    for r in incoming_rows:
        src = all_topics_map.get(r.prerequisite_topic_id)
        if not src:
            continue
        is_ext = src.course_id != course.id
        if is_ext and src.id not in external_added:
            src_course = all_courses_map.get(src.course_id)
            ext_code = f"{src_course.code}:{src.code}" if src_course else src.code
            dag_nodes.append(
                {
                    "id": str(src.id),
                    "topic_id": src.id,
                    "course_id": src.course_id,
                    "code": ext_code,
                    "title": src.title,
                    "topo_rank": 0,
                    "is_external": True,
                    "is_optional": bool(src.is_optional),
                    "color": "gray",
                    "progress_p": 0.0,
                    "effective_m": 0.0,
                    "mastery_status_label": "Tiên quyết liên môn",
                }
            )
            external_added.add(src.id)
        dag_edges.append(
            {
                "id": f"e-{r.prerequisite_topic_id}-{r.topic_id}",
                "edge_id": r.id,
                "source": str(r.prerequisite_topic_id),
                "target": str(r.topic_id),
                "is_external": is_ext,
            }
        )

    course_study_time = estimate_study_time_breakdown(
        reading_minutes=course_read_minutes,
        exercise_weights=course_ex_weights_list,
        question_count=course_question_total,
    )

    instructor = db.get(User, course.instructor_id)
    return {
        "course": {
            "id": course.id,
            "code": course.code,
            "title": course.title,
            "description": course.description,
            "is_published": course.is_published,
            "instructor_id": course.instructor_id,
            "instructor_name": instructor.full_name if instructor else "Giảng viên SmartLearn",
        },
        "core_topic_count": core_topic_count,
        "optional_topic_count": optional_topic_count,
        "course_study_time": course_study_time,
        "is_enrolled": enrollment is not None,
        "diagnostic_completed": bool(enrollment and enrollment.diagnostic_completed),
        "course_progress": {
            "course_done_lessons": progress["course_done_lessons"],
            "course_total_lessons": progress["course_total_lessons"],
            "course_progress_p": progress["course_progress_p"],
        },
        "course_gap_summary": course_profile["summary"],
        "mastery_thresholds": course_profile["thresholds"],
        "recommendations": recommendations["top_recommendations"],
        "resume_lesson": (
            {
                "id": resume_lesson.id,
                "title": resume_lesson.title,
                "topic_id": resume_lesson.topic_id,
            }
            if resume_lesson
            else None
        ),
        "dag": {
            "nodes": dag_nodes,
            "edges": dag_edges,
        },
        "topics": topic_cards,
    }


@router.get("/courses/{course_id}/lessons/{lesson_id}")
def api_lesson_reader(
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
    completed_ids = set(progress["completed_lesson_ids"])

    flat_lessons: list[Lesson] = curriculum["flat_lessons"]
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
    topic_exercises = (
        db.query(CodingExercise)
        .filter(CodingExercise.topic_id == topic.id)
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    )

    outline = []
    for t in curriculum["ordered_topics"]:
        tp = progress["topics"].get(t.id, {"done_count": 0, "total_count": 0, "progress_p": 0.0})
        outline.append(
            {
                "id": t.id,
                "code": t.code,
                "title": t.title,
                "is_optional": bool(t.is_optional),
                "progress_p": tp["progress_p"],
                "done_count": tp["done_count"],
                "total_count": tp["total_count"],
                "lessons": [
                    {
                        "id": item.id,
                        "title": item.title,
                        "estimated_minutes": item.estimated_minutes,
                        "is_completed": item.id in completed_ids,
                    }
                    for item in curriculum["lessons_by_topic"].get(t.id, [])
                ],
            }
        )

    return {
        "course": {
            "id": course.id,
            "code": course.code,
            "title": course.title,
            "is_published": course.is_published,
        },
        "topic": {
            "id": topic.id,
            "code": topic.code,
            "title": topic.title,
            "is_optional": bool(topic.is_optional),
        },
        "lesson": {
            "id": lesson.id,
            "topic_id": lesson.topic_id,
            "title": lesson.title,
            "content_md": lesson.content_md,
            "order_index": lesson.order_index,
            "estimated_minutes": lesson.estimated_minutes,
        },
        "is_completed": lesson.id in completed_ids,
        "topic_progress": topic_prog,
        "course_progress": {
            "course_done_lessons": progress["course_done_lessons"],
            "course_total_lessons": progress["course_total_lessons"],
            "course_progress_p": progress["course_progress_p"],
        },
        "topic_question_count": topic_question_count,
        "topic_exercise_count": len(topic_exercises),
        "first_exercise_id": topic_exercises[0].id if topic_exercises else None,
        "outline": outline,
        "prev_lesson": (
            {"id": prev_lesson.id, "title": prev_lesson.title} if prev_lesson else None
        ),
        "next_lesson": (
            {"id": next_lesson.id, "title": next_lesson.title} if next_lesson else None
        ),
    }


@router.post(
    "/courses/{course_id}/lessons/{lesson_id}/progress",
    response_model=LessonProgressResponse,
)
def api_update_lesson_progress(
    course_id: int,
    lesson_id: int,
    payload: LessonProgressRequest,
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
    set_lesson_completion(db, student_id=user.id, lesson_id=lesson.id, is_completed=payload.completed)

    t_prog = get_topic_progress(db, student_id=user.id, topic_id=topic.id)
    c_prog = get_course_progress(db, student_id=user.id, course_id=course.id)

    curriculum = _build_ordered_course_curriculum(db, course)
    flat_lessons: list[Lesson] = curriculum["flat_lessons"]
    next_lesson_id: Optional[int] = None
    for idx, item in enumerate(flat_lessons):
        if item.id == lesson.id and idx + 1 < len(flat_lessons):
            next_lesson_id = flat_lessons[idx + 1].id
            break

    if payload.completed:
        msg = (
            f"Đã hoàn thành '{lesson.title}'! "
            f"Tiến độ đọc bài chủ đề {topic.code} đạt {t_prog['progress_p']}% "
            f"({t_prog['done_count']}/{t_prog['total_count']} bài)."
        )
    else:
        msg = f"Đã bỏ đánh dấu hoàn thành bài '{lesson.title}'."

    return LessonProgressResponse(
        message=msg,
        course_id=course.id,
        lesson_id=lesson.id,
        is_completed=payload.completed,
        topic_progress=t_prog,
        course_progress={
            "course_done_lessons": c_prog["course_done_lessons"],
            "course_total_lessons": c_prog["course_total_lessons"],
            "course_progress_p": c_prog["course_progress_p"],
        },
        next_lesson_id=next_lesson_id,
    )
