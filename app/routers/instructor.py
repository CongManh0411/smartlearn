import json
from pathlib import Path
from typing import Any, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Request, UploadFile, status
from fastapi.responses import Response, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app import config as app_config
from app.database import get_db
from app.models import (
    CodingExercise,
    CodingTestCase,
    Course,
    CourseEnrollment,
    ERROR_TYPES,
    Lesson,
    QUESTION_TYPES,
    Question,
    SKILL_DIMENSIONS,
    StudentItemState,
    StudentLessonProgress,
    Topic,
    TopicPrerequisite,
    User,
)
from app.security import flash_message, pop_flashes, require_roles
from app.seed import SAMPLE_CURRICULUM_PATH
from app.services.analytics_service import get_instructor_course_analytics
from app.services.dag_validator import (
    compute_blocking_factors,
    topological_sort,
    validate_edge_addition,
)
from app.services.json_importer import (
    CurriculumImportError,
    export_course_to_dict,
    import_curriculum_json,
    load_curriculum_file,
)
from app.services.quiz_grader import (
    DIFFICULTY_LABELS,
    ERROR_TYPE_LABELS,
    ERROR_TYPE_SHORT_LABELS,
    QUESTION_TYPE_LABELS,
    SKILL_DIMENSION_LABELS,
    normalize_options,
)

router = APIRouter(prefix="/instructor", tags=["instructor"])
api_router = APIRouter(tags=["instructor-analytics"])
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


def _get_manageable_course(course_id: int, user: User, db: Session) -> Course:
    course = db.get(Course, course_id)
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy khóa học.")
    if user.role != "admin" and course.instructor_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền chỉnh sửa khóa học thuộc giảng viên khác.",
        )
    return course


def _get_manageable_topic(topic_id: int, user: User, db: Session) -> tuple[Topic, Course]:
    topic = db.get(Topic, topic_id)
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy chủ đề.")
    course = _get_manageable_course(topic.course_id, user, db)
    return topic, course


def _get_manageable_lesson(lesson_id: int, user: User, db: Session) -> tuple[Lesson, Topic, Course]:
    lesson = db.get(Lesson, lesson_id)
    if not lesson:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bài giảng.")
    topic, course = _get_manageable_topic(lesson.topic_id, user, db)
    return lesson, topic, course


def _get_manageable_question(question_id: int, user: User, db: Session) -> tuple[Question, Topic, Course]:
    question = db.get(Question, question_id)
    if not question:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy câu hỏi.")
    topic, course = _get_manageable_topic(question.topic_id, user, db)
    return question, topic, course


def _get_manageable_exercise(exercise_id: int, user: User, db: Session) -> tuple[CodingExercise, Topic, Course]:
    exercise = db.get(CodingExercise, exercise_id)
    if not exercise:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy bài tập code.")
    topic, course = _get_manageable_topic(exercise.topic_id, user, db)
    return exercise, topic, course


def build_course_mermaid_dag(
    course: Course,
    ordered_topics: list[Topic],
    incoming_prereq_rows: list[TopicPrerequisite],
    all_topics_map: dict[int, Topic],
    all_courses_map: dict[int, Course],
) -> str:
    """Sinh mã sơ đồ Mermaid `flowchart LR` minh họa cây chủ đề tiên quyết của khóa học."""
    if not ordered_topics:
        return ""

    def _safe_label(text: str) -> str:
        return text.replace('"', "'").replace("\n", " ")

    lines = ["flowchart LR"]
    external_ids: set[int] = set()

    for row in incoming_prereq_rows:
        src = all_topics_map.get(row.prerequisite_topic_id)
        if src and src.course_id != course.id:
            external_ids.add(src.id)

    for ext_id in sorted(external_ids):
        ext_topic = all_topics_map[ext_id]
        ext_course = all_courses_map.get(ext_topic.course_id)
        c_prefix = f"{ext_course.code}:" if ext_course else ""
        lbl = _safe_label(f"{c_prefix}{ext_topic.code}. {ext_topic.title}")
        lines.append(f'    N{ext_topic.id}(["{lbl}"]):::extNode')

    for t in ordered_topics:
        lbl = _safe_label(f"{t.code}. {t.title}")
        lines.append(f'    N{t.id}["{lbl}"]:::courseNode')

    for row in incoming_prereq_rows:
        src = all_topics_map.get(row.prerequisite_topic_id)
        dst = all_topics_map.get(row.topic_id)
        if src and dst:
            arrow = "==>" if src.course_id != dst.course_id else "-->"
            lines.append(f"    N{src.id} {arrow} N{dst.id}")

    lines.append("    classDef courseNode fill:#eff6ff,stroke:#2563eb,stroke-width:1.5px,color:#1e293b;")
    lines.append("    classDef extNode fill:#fef3c7,stroke:#d97706,stroke-dasharray: 4 3,color:#78350f;")
    return "\n".join(lines)


@router.get("")
def instructor_dashboard(
    request: Request,
    course_id: Optional[str] = Query(default=None),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    query = db.query(Course)
    if instructor.role != "admin":
        query = query.filter(Course.instructor_id == instructor.id)
    courses = query.order_by(Course.id.asc()).all()

    parsed_course_id: Optional[int] = None
    if course_id is not None and str(course_id).strip().isdigit():
        cid_val = int(str(course_id).strip())
        if any(c.id == cid_val for c in courses):
            parsed_course_id = cid_val
    if parsed_course_id is None and courses:
        parsed_course_id = courses[0].id

    course_cards: list[dict[str, Any]] = []
    total_topics = 0
    total_lessons = 0
    total_students = 0
    selected_analytics: Optional[dict[str, Any]] = None

    for c in courses:
        topics = db.query(Topic).filter(Topic.course_id == c.id).all()
        t_ids = [t.id for t in topics]
        l_count = db.query(Lesson).filter(Lesson.topic_id.in_(t_ids)).count() if t_ids else 0
        q_count = db.query(Question).filter(Question.topic_id.in_(t_ids)).count() if t_ids else 0
        ex_count = db.query(CodingExercise).filter(CodingExercise.topic_id.in_(t_ids)).count() if t_ids else 0
        enr_count = db.query(CourseEnrollment).filter(CourseEnrollment.course_id == c.id).count()

        c_analytics = get_instructor_course_analytics(db, c)
        if c.id == parsed_course_id:
            selected_analytics = c_analytics

        total_topics += len(topics)
        total_lessons += l_count
        total_students += c_analytics["overview"]["student_count"]

        course_cards.append(
            {
                "course": c,
                "topic_count": len(topics),
                "lesson_count": l_count,
                "question_count": q_count,
                "exercise_count": ex_count,
                "enrollment_count": enr_count,
                "student_count": c_analytics["overview"]["student_count"],
                "avg_progress_p": c_analytics["overview"]["avg_progress_p"],
                "diagnostic_rate": c_analytics["overview"]["diagnostic_completion_rate"],
                "root_gap_students": c_analytics["overview"]["students_with_root_gap_count"],
                "highest_gap_topic": c_analytics["highest_gap_topic"],
            }
        )

    summary = {
        "course_count": len(courses),
        "published_count": sum(1 for c in courses if c.is_published),
        "topic_count": total_topics,
        "lesson_count": total_lessons,
        "enrollment_count": total_students,
    }

    return templates.TemplateResponse(
        request=request,
        name="instructor/dashboard.html",
        context={
            "user": instructor,
            "course_cards": course_cards,
            "summary": summary,
            "selected_course_id": parsed_course_id,
            "selected_analytics": selected_analytics,
            "flashes": pop_flashes(request),
        },
    )


@router.get("/courses/{course_id}/analytics")
def instructor_course_analytics_page(
    request: Request,
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    analytics = get_instructor_course_analytics(db, course)

    manageable_query = db.query(Course)
    if instructor.role != "admin":
        manageable_query = manageable_query.filter(Course.instructor_id == instructor.id)
    sibling_courses = manageable_query.order_by(Course.id.asc()).all()

    return templates.TemplateResponse(
        request=request,
        name="instructor/course_analytics.html",
        context={
            "user": instructor,
            "course": course,
            "analytics": analytics,
            "sibling_courses": sibling_courses,
            "flashes": pop_flashes(request),
        },
    )


@api_router.get("/api/instructor/courses/{course_id}/analytics")
def instructor_course_analytics_api(
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    """API JSON Chẩn đoán Lớp học cho Giảng viên (kiểm tra chặt RBAC quyền sở hữu khóa học; Admin xem toàn bộ)."""
    course = _get_manageable_course(course_id, instructor, db)
    return get_instructor_course_analytics(db, course)


@router.post("/courses/create")
def create_course(
    request: Request,
    code: str = Form(...),
    title: str = Form(...),
    description: str = Form(""),
    is_published: Optional[str] = Form(None),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    code_clean = code.strip().upper()
    title_clean = title.strip()
    if len(code_clean) < 2 or not title_clean:
        flash_message(request, "danger", "Mã khóa học (tối thiểu 2 ký tự) và tên khóa học không được để trống.")
        return RedirectResponse(url="/instructor", status_code=303)

    if db.query(Course).filter(Course.code == code_clean).first():
        flash_message(request, "danger", f"Mã khóa học '{code_clean}' đã tồn tại trong hệ thống.")
        return RedirectResponse(url="/instructor", status_code=303)

    course = Course(
        code=code_clean,
        title=title_clean,
        description=description.strip() or None,
        instructor_id=instructor.id,
        is_published=bool(is_published),
    )
    db.add(course)
    db.commit()
    db.refresh(course)

    flash_message(request, "success", f"Đã tạo khóa học '{course.code} – {course.title}'.")
    return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)


@router.get("/courses/{course_id}")
def manage_course_detail(
    request: Request,
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)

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

    # Tính chỉ số tác động chặn B(u) trên toàn đồ thị liên thông
    global_edges = [(r.prerequisite_topic_id, r.topic_id) for r in all_prereq_rows]
    blocking_scores = compute_blocking_factors(
        nodes=[t.id for t in all_topics],
        edges=global_edges,
    )

    prereqs_by_topic: dict[int, list[dict[str, Any]]] = {t.id: [] for t in ordered_topics}
    for r in incoming_prereq_rows:
        src = all_topics_map.get(r.prerequisite_topic_id)
        if src:
            src_course = all_courses_map.get(src.course_id)
            label = src.code if src.course_id == course.id else f"{src_course.code if src_course else '?'}:{src.code}"
            prereqs_by_topic[r.topic_id].append(
                {
                    "edge_id": r.id,
                    "topic": src,
                    "label": label,
                    "is_external": src.course_id != course.id,
                }
            )

    topic_rows: list[dict[str, Any]] = []
    for topo_rank, t in enumerate(ordered_topics, start=1):
        lesson_count = db.query(Lesson).filter(Lesson.topic_id == t.id).count()
        question_count = db.query(Question).filter(Question.topic_id == t.id).count()
        exercise_count = db.query(CodingExercise).filter(CodingExercise.topic_id == t.id).count()
        topic_rows.append(
            {
                "topo_rank": topo_rank,
                "topic": t,
                "prerequisites": prereqs_by_topic.get(t.id, []),
                "blocking_b": blocking_scores.get(t.id, 0.0),
                "lesson_count": lesson_count,
                "question_count": question_count,
                "exercise_count": exercise_count,
            }
        )

    # Danh sách chủ đề có thể chọn làm tiên quyết (cùng khóa hoặc khóa khác đã xuất bản / cùng giảng viên)
    candidate_prereq_topics: list[dict[str, Any]] = []
    for t in all_topics:
        t_course = all_courses_map.get(t.course_id)
        if not t_course:
            continue
        if (
            t.course_id == course.id
            or t_course.is_published
            or t_course.instructor_id == instructor.id
            or instructor.role == "admin"
        ):
            prefix = "" if t.course_id == course.id else f"[{t_course.code}] "
            candidate_prereq_topics.append(
                {
                    "id": t.id,
                    "course_code": t_course.code,
                    "is_same_course": t.course_id == course.id,
                    "display": f"{prefix}{t.code} – {t.title}",
                }
            )

    mermaid_dag = build_course_mermaid_dag(
        course=course,
        ordered_topics=ordered_topics,
        incoming_prereq_rows=incoming_prereq_rows,
        all_topics_map=all_topics_map,
        all_courses_map=all_courses_map,
    )

    return templates.TemplateResponse(
        request=request,
        name="instructor/course_detail.html",
        context={
            "user": instructor,
            "course": course,
            "topic_rows": topic_rows,
            "ordered_topics": ordered_topics,
            "candidate_prereq_topics": candidate_prereq_topics,
            "mermaid_dag": mermaid_dag,
            "next_order_index": len(ordered_topics) + 1,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/courses/{course_id}/update")
def update_course(
    request: Request,
    course_id: int,
    code: str = Form(...),
    title: str = Form(...),
    description: str = Form(""),
    is_published: Optional[str] = Form(None),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    code_clean = code.strip().upper()
    title_clean = title.strip()
    if len(code_clean) < 2 or not title_clean:
        flash_message(request, "danger", "Mã khóa học và tiêu đề không hợp lệ.")
        return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

    duplicate = db.query(Course).filter(Course.code == code_clean, Course.id != course.id).first()
    if duplicate:
        flash_message(request, "danger", f"Mã khóa học '{code_clean}' đã được sử dụng bởi khóa học khác.")
        return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

    course.code = code_clean
    course.title = title_clean
    course.description = description.strip() or None
    course.is_published = bool(is_published)
    db.commit()

    flash_message(request, "success", f"Đã cập nhật thông tin khóa học '{course.code}'.")
    return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)


@router.post("/courses/{course_id}/toggle-publish")
def toggle_publish_course(
    request: Request,
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    course.is_published = not course.is_published
    db.commit()
    label = "Xuất bản" if course.is_published else "Chuyển về Bản nháp"
    flash_message(request, "info", f"Đã {label} khóa học '{course.code}'.")
    referer = request.headers.get("referer") or ""
    if "/admin" in referer and instructor.role == "admin":
        return RedirectResponse(url="/admin", status_code=303)
    return RedirectResponse(url="/instructor", status_code=303)


@router.post("/courses/{course_id}/delete")
def delete_course(
    request: Request,
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    topic_ids = [row[0] for row in db.query(Topic.id).filter(Topic.course_id == course.id).all()]
    if topic_ids:
        lesson_ids = [row[0] for row in db.query(Lesson.id).filter(Lesson.topic_id.in_(topic_ids)).all()]
        if lesson_ids:
            db.query(StudentLessonProgress).filter(StudentLessonProgress.lesson_id.in_(lesson_ids)).delete(
                synchronize_session=False
            )
        db.query(StudentItemState).filter(StudentItemState.topic_id.in_(topic_ids)).delete(
            synchronize_session=False
        )
        db.query(TopicPrerequisite).filter(
            or_(
                TopicPrerequisite.topic_id.in_(topic_ids),
                TopicPrerequisite.prerequisite_topic_id.in_(topic_ids),
            )
        ).delete(synchronize_session=False)

    course_code = course.code
    db.delete(course)
    db.commit()
    flash_message(request, "info", f"Đã xóa khóa học '{course_code}' và toàn bộ học liệu trực thuộc.")
    return RedirectResponse(url="/instructor", status_code=303)


@router.post("/courses/{course_id}/topics/create")
def create_topic(
    request: Request,
    course_id: int,
    code: str = Form(...),
    title: str = Form(...),
    description: str = Form(""),
    order_index: int = Form(1),
    prerequisite_ids: list[int] = Form(default=[]),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    code_clean = code.strip().upper()
    title_clean = title.strip()

    if not code_clean or not title_clean:
        flash_message(request, "danger", "Mã chủ đề và tên chủ đề không được để trống.")
        return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

    exists = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == code_clean).first()
    if exists:
        flash_message(request, "danger", f"Mã chủ đề '{code_clean}' đã tồn tại trong khóa học '{course.code}'.")
        return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

    new_topic = Topic(
        course_id=course.id,
        code=code_clean,
        title=title_clean,
        description=description.strip() or None,
        order_index=order_index,
    )
    db.add(new_topic)
    db.flush()

    all_topics = db.query(Topic).all()
    all_courses = {c.id: c.code for c in db.query(Course).all()}
    label_lookup = {
        t.id: t.code if t.course_id == course.id else f"{all_courses.get(t.course_id, '?')}:{t.code}"
        for t in all_topics
    }
    existing_edges = [
        (r.prerequisite_topic_id, r.topic_id)
        for r in db.query(TopicPrerequisite).all()
    ]

    for prereq_id in dict.fromkeys(prerequisite_ids):
        prereq_topic = db.get(Topic, prereq_id)
        if not prereq_topic:
            db.rollback()
            flash_message(request, "danger", f"Không tìm thấy chủ đề tiên quyết ID={prereq_id}.")
            return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

        is_valid, _, err_msg = validate_edge_addition(
            existing_edges=existing_edges,
            prerequisite_topic_id=prereq_id,
            topic_id=new_topic.id,
            nodes=[t.id for t in all_topics],
            label_lookup=label_lookup,
        )
        if not is_valid:
            db.rollback()
            flash_message(request, "danger", err_msg or "Cạnh tiên quyết không hợp lệ.")
            return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

        db.add(TopicPrerequisite(prerequisite_topic_id=prereq_id, topic_id=new_topic.id))
        existing_edges.append((prereq_id, new_topic.id))

    db.commit()
    flash_message(request, "success", f"Đã thêm chủ đề '{new_topic.code} – {new_topic.title}' vào đồ thị DAG.")
    return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)


@router.get("/topics/{topic_id}/edit")
def edit_topic_page(
    request: Request,
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    return templates.TemplateResponse(
        request=request,
        name="instructor/topic_edit.html",
        context={
            "user": instructor,
            "course": course,
            "topic": topic,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/topics/{topic_id}/update")
def update_topic(
    request: Request,
    topic_id: int,
    code: str = Form(...),
    title: str = Form(...),
    description: str = Form(""),
    order_index: int = Form(1),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    code_clean = code.strip().upper()
    title_clean = title.strip()

    if not code_clean or not title_clean:
        flash_message(request, "danger", "Mã chủ đề và tên chủ đề không được để trống.")
        return RedirectResponse(url=f"/instructor/topics/{topic.id}/edit", status_code=303)

    dup = (
        db.query(Topic)
        .filter(Topic.course_id == course.id, Topic.code == code_clean, Topic.id != topic.id)
        .first()
    )
    if dup:
        flash_message(request, "danger", f"Mã chủ đề '{code_clean}' đã tồn tại trong khóa học này.")
        return RedirectResponse(url=f"/instructor/topics/{topic.id}/edit", status_code=303)

    topic.code = code_clean
    topic.title = title_clean
    topic.description = description.strip() or None
    topic.order_index = order_index
    db.commit()

    flash_message(request, "success", f"Đã cập nhật chủ đề '{topic.code} – {topic.title}'.")
    return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)


@router.post("/topics/{topic_id}/delete")
def delete_topic(
    request: Request,
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    lesson_ids = [row[0] for row in db.query(Lesson.id).filter(Lesson.topic_id == topic.id).all()]
    if lesson_ids:
        db.query(StudentLessonProgress).filter(StudentLessonProgress.lesson_id.in_(lesson_ids)).delete(
            synchronize_session=False
        )
    db.query(StudentItemState).filter(StudentItemState.topic_id == topic.id).delete(
        synchronize_session=False
    )
    db.query(TopicPrerequisite).filter(
        or_(
            TopicPrerequisite.topic_id == topic.id,
            TopicPrerequisite.prerequisite_topic_id == topic.id,
        )
    ).delete(synchronize_session=False)

    t_code = topic.code
    db.delete(topic)
    db.commit()
    flash_message(request, "info", f"Đã xóa chủ đề '{t_code}' và các cạnh tiên quyết liên quan.")
    return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)


@router.post("/courses/{course_id}/prerequisites/add")
def add_prerequisite_edge(
    request: Request,
    course_id: int,
    prerequisite_topic_id: int = Form(...),
    topic_id: int = Form(...),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    target_topic = db.get(Topic, topic_id)
    prereq_topic = db.get(Topic, prerequisite_topic_id)

    if not target_topic or target_topic.course_id != course.id:
        flash_message(request, "danger", "Chủ đề đích không thuộc khóa học hiện tại.")
        return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

    if not prereq_topic:
        flash_message(request, "danger", "Không tìm thấy chủ đề tiên quyết được chọn.")
        return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

    all_courses = {c.id: c.code for c in db.query(Course).all()}
    all_topics = db.query(Topic).all()
    label_lookup = {
        t.id: t.code if t.course_id == course.id else f"{all_courses.get(t.course_id, '?')}:{t.code}"
        for t in all_topics
    }
    existing_edges = [
        (r.prerequisite_topic_id, r.topic_id)
        for r in db.query(TopicPrerequisite).all()
    ]

    is_valid, _, err_msg = validate_edge_addition(
        existing_edges=existing_edges,
        prerequisite_topic_id=prerequisite_topic_id,
        topic_id=topic_id,
        nodes=[t.id for t in all_topics],
        label_lookup=label_lookup,
    )
    if not is_valid:
        flash_message(request, "danger", err_msg or "Không thể thêm cạnh tiên quyết do vi phạm ràng buộc DAG.")
        return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

    db.add(TopicPrerequisite(prerequisite_topic_id=prerequisite_topic_id, topic_id=topic_id))
    db.commit()
    flash_message(
        request,
        "success",
        f"Đã thiết lập quan hệ tiên quyết: {label_lookup[prerequisite_topic_id]} → {label_lookup[topic_id]} (DAG hợp lệ).",
    )
    return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)


@router.post("/courses/{course_id}/prerequisites/{edge_id}/delete")
def delete_prerequisite_edge(
    request: Request,
    course_id: int,
    edge_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    edge = db.get(TopicPrerequisite, edge_id)
    if not edge:
        flash_message(request, "warning", "Cạnh tiên quyết không tồn tại.")
        return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)

    target_topic = db.get(Topic, edge.topic_id)
    if not target_topic or target_topic.course_id != course.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Không hợp lệ.")

    db.delete(edge)
    db.commit()
    flash_message(request, "info", "Đã gỡ bỏ cạnh tiên quyết khỏi đồ thị DAG.")
    return RedirectResponse(url=f"/instructor/courses/{course.id}", status_code=303)


@router.get("/topics/{topic_id}")
def manage_topic_lessons(
    request: Request,
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    lessons = (
        db.query(Lesson)
        .filter(Lesson.topic_id == topic.id)
        .order_by(Lesson.order_index.asc(), Lesson.id.asc())
        .all()
    )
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
    exercise_rows = []
    for ex in exercises:
        tcs = ex.test_cases or []
        exercise_rows.append(
            {
                "exercise": ex,
                "total_cases": len(tcs),
                "sample_cases": sum(1 for tc in tcs if not tc.is_hidden),
                "hidden_cases": sum(1 for tc in tcs if tc.is_hidden),
            }
        )

    prereq_rows = db.query(TopicPrerequisite).filter(TopicPrerequisite.topic_id == topic.id).all()
    prereq_topics = [db.get(Topic, r.prerequisite_topic_id) for r in prereq_rows]
    prereq_topics = [t for t in prereq_topics if t is not None]

    return templates.TemplateResponse(
        request=request,
        name="instructor/topic_detail.html",
        context={
            "user": instructor,
            "course": course,
            "topic": topic,
            "lessons": lessons,
            "questions": questions,
            "exercise_rows": exercise_rows,
            "question_type_labels": QUESTION_TYPE_LABELS,
            "skill_labels": SKILL_DIMENSION_LABELS,
            "error_short_labels": ERROR_TYPE_SHORT_LABELS,
            "difficulty_labels": DIFFICULTY_LABELS,
            "prereq_topics": prereq_topics,
            "flashes": pop_flashes(request),
        },
    )


@router.get("/topics/{topic_id}/lessons/new")
def new_lesson_page(
    request: Request,
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    existing_count = db.query(Lesson).filter(Lesson.topic_id == topic.id).count()
    default_md = (
        f"# {topic.code}: Tiêu đề bài giảng\n\n"
        "Trình bày khái niệm cốt lõi kèm ví dụ mã nguồn Python minh họa:\n\n"
        "```python\n"
        "def solve_example(x: int) -> int:\n"
        "    return x * 2\n\n"
        "print(solve_example(21))\n"
        "```\n\n"
        "> **Lưu ý:** Ghi chú lỗi sai thường gặp để sinh viên tránh mắc phải."
    )
    return templates.TemplateResponse(
        request=request,
        name="instructor/lesson_form.html",
        context={
            "user": instructor,
            "course": course,
            "topic": topic,
            "lesson": None,
            "default_order": existing_count + 1,
            "default_md": default_md,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/topics/{topic_id}/lessons/create")
def create_lesson(
    request: Request,
    topic_id: int,
    title: str = Form(...),
    content_md: str = Form(...),
    order_index: int = Form(1),
    estimated_minutes: int = Form(10),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    title_clean = title.strip()
    if not title_clean or not content_md.strip():
        flash_message(request, "danger", "Tiêu đề và nội dung Markdown của bài giảng không được để trống.")
        return RedirectResponse(url=f"/instructor/topics/{topic.id}/lessons/new", status_code=303)

    lesson = Lesson(
        topic_id=topic.id,
        title=title_clean,
        content_md=content_md,
        order_index=order_index,
        estimated_minutes=max(1, estimated_minutes),
    )
    db.add(lesson)
    db.commit()

    flash_message(request, "success", f"Đã tạo bài giảng '{lesson.title}' cho chủ đề {topic.code}.")
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


@router.get("/lessons/{lesson_id}/edit")
def edit_lesson_page(
    request: Request,
    lesson_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    lesson, topic, course = _get_manageable_lesson(lesson_id, instructor, db)
    return templates.TemplateResponse(
        request=request,
        name="instructor/lesson_form.html",
        context={
            "user": instructor,
            "course": course,
            "topic": topic,
            "lesson": lesson,
            "default_order": lesson.order_index,
            "default_md": lesson.content_md,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/lessons/{lesson_id}/update")
def update_lesson(
    request: Request,
    lesson_id: int,
    title: str = Form(...),
    content_md: str = Form(...),
    order_index: int = Form(1),
    estimated_minutes: int = Form(10),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    lesson, topic, _ = _get_manageable_lesson(lesson_id, instructor, db)
    title_clean = title.strip()
    if not title_clean or not content_md.strip():
        flash_message(request, "danger", "Tiêu đề và nội dung Markdown không được để trống.")
        return RedirectResponse(url=f"/instructor/lessons/{lesson.id}/edit", status_code=303)

    lesson.title = title_clean
    lesson.content_md = content_md
    lesson.order_index = order_index
    lesson.estimated_minutes = max(1, estimated_minutes)
    db.commit()

    flash_message(request, "success", f"Đã lưu cập nhật bài giảng '{lesson.title}'.")
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


@router.post("/lessons/{lesson_id}/delete")
def delete_lesson(
    request: Request,
    lesson_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    lesson, topic, _ = _get_manageable_lesson(lesson_id, instructor, db)
    db.query(StudentLessonProgress).filter(StudentLessonProgress.lesson_id == lesson.id).delete(
        synchronize_session=False
    )
    l_title = lesson.title
    db.delete(lesson)
    db.commit()

    flash_message(request, "info", f"Đã xóa bài giảng '{l_title}'.")
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


# ---------------------------------------------------------------------------
# Chặng 3: CRUD Ngân hàng Câu hỏi Trắc nghiệm 4 dạng & Gắn nhãn 5 loại lỗi
# ---------------------------------------------------------------------------
def _build_option_slots_for_form(question: Optional[Question]) -> list[dict[str, str]]:
    existing = {opt["key"]: opt for opt in normalize_options(question.options_json)} if question else {}
    slots: list[dict[str, str]] = []
    for key in ("A", "B", "C", "D"):
        opt = existing.get(key, {})
        slots.append(
            {
                "key": key,
                "text": opt.get("text") or "",
                "distractor_error_type": opt.get("distractor_error_type") or "",
            }
        )
    return slots


def _extract_options_from_form(form_data: Any, question_type: str) -> Optional[list[dict[str, Optional[str]]]]:
    if question_type == "fill_in_code":
        return None
    options: list[dict[str, Optional[str]]] = []
    for key in ("A", "B", "C", "D"):
        txt = str(form_data.get(f"opt_{key}_text") or "").strip()
        err = str(form_data.get(f"opt_{key}_error") or "").strip()
        if txt:
            options.append(
                {
                    "key": key,
                    "text": txt,
                    "distractor_error_type": err if err in ERROR_TYPES else None,
                }
            )
    return options if options else None


@router.get("/topics/{topic_id}/questions/new")
def new_question_page(
    request: Request,
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    return templates.TemplateResponse(
        request=request,
        name="instructor/question_form.html",
        context={
            "user": instructor,
            "course": course,
            "topic": topic,
            "question": None,
            "option_slots": _build_option_slots_for_form(None),
            "question_type_labels": QUESTION_TYPE_LABELS,
            "skill_labels": SKILL_DIMENSION_LABELS,
            "error_labels": ERROR_TYPE_LABELS,
            "difficulty_labels": DIFFICULTY_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/topics/{topic_id}/questions/create")
async def create_question(
    request: Request,
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, _ = _get_manageable_topic(topic_id, instructor, db)
    form = await request.form()

    q_type = str(form.get("question_type") or "concept_mcq").strip()
    q_skill = str(form.get("skill_dimension") or "theory").strip()
    q_err = str(form.get("primary_error_type") or "concept").strip()
    q_weight = max(1, min(3, int(form.get("difficulty_weight") or 1)))
    prompt_md = str(form.get("prompt_md") or "").strip()
    code_snippet = str(form.get("code_snippet") or "").rstrip() or None
    correct_answer = str(form.get("correct_answer") or "").strip()
    explanation_md = str(form.get("explanation_md") or "").strip() or None

    if q_type not in QUESTION_TYPES or q_skill not in SKILL_DIMENSIONS or q_err not in ERROR_TYPES:
        flash_message(request, "danger", "Loại câu hỏi, chiều kỹ năng hoặc nhãn lỗi sai không hợp lệ.")
        return RedirectResponse(url=f"/instructor/topics/{topic.id}/questions/new", status_code=303)

    if not prompt_md or not correct_answer:
        flash_message(request, "danger", "Nội dung câu hỏi và đáp án đúng không được để trống.")
        return RedirectResponse(url=f"/instructor/topics/{topic.id}/questions/new", status_code=303)

    options_json = _extract_options_from_form(form, q_type)
    if q_type != "fill_in_code":
        if not options_json or len(options_json) < 2:
            flash_message(request, "danger", "Câu hỏi trắc nghiệm cần nhập ít nhất 2 phương án lựa chọn.")
            return RedirectResponse(url=f"/instructor/topics/{topic.id}/questions/new", status_code=303)
        valid_keys = {opt["key"] for opt in options_json}
        correct_answer = correct_answer.upper()
        if correct_answer not in valid_keys:
            flash_message(
                request,
                "danger",
                f"Đáp án đúng '{correct_answer}' phải nằm trong các phương án đã nhập ({', '.join(sorted(valid_keys))}).",
            )
            return RedirectResponse(url=f"/instructor/topics/{topic.id}/questions/new", status_code=303)
        for opt in options_json:
            if opt["key"] == correct_answer:
                opt["distractor_error_type"] = None

    db.add(
        Question(
            topic_id=topic.id,
            question_type=q_type,
            skill_dimension=q_skill,
            difficulty_weight=q_weight,
            prompt_md=prompt_md,
            code_snippet=code_snippet,
            options_json=options_json,
            correct_answer=correct_answer,
            explanation_md=explanation_md,
            primary_error_type=q_err,
        )
    )
    db.commit()
    flash_message(request, "success", f"Đã thêm câu hỏi mới ({QUESTION_TYPE_LABELS[q_type]}) vào chủ đề {topic.code}.")
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


@router.get("/questions/{question_id}/edit")
def edit_question_page(
    request: Request,
    question_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    question, topic, course = _get_manageable_question(question_id, instructor, db)
    return templates.TemplateResponse(
        request=request,
        name="instructor/question_form.html",
        context={
            "user": instructor,
            "course": course,
            "topic": topic,
            "question": question,
            "option_slots": _build_option_slots_for_form(question),
            "question_type_labels": QUESTION_TYPE_LABELS,
            "skill_labels": SKILL_DIMENSION_LABELS,
            "error_labels": ERROR_TYPE_LABELS,
            "difficulty_labels": DIFFICULTY_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/questions/{question_id}/update")
async def update_question(
    request: Request,
    question_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    question, topic, _ = _get_manageable_question(question_id, instructor, db)
    form = await request.form()

    q_type = str(form.get("question_type") or "concept_mcq").strip()
    q_skill = str(form.get("skill_dimension") or "theory").strip()
    q_err = str(form.get("primary_error_type") or "concept").strip()
    q_weight = max(1, min(3, int(form.get("difficulty_weight") or 1)))
    prompt_md = str(form.get("prompt_md") or "").strip()
    code_snippet = str(form.get("code_snippet") or "").rstrip() or None
    correct_answer = str(form.get("correct_answer") or "").strip()
    explanation_md = str(form.get("explanation_md") or "").strip() or None

    if q_type not in QUESTION_TYPES or q_skill not in SKILL_DIMENSIONS or q_err not in ERROR_TYPES:
        flash_message(request, "danger", "Thông tin phân loại câu hỏi không hợp lệ.")
        return RedirectResponse(url=f"/instructor/questions/{question.id}/edit", status_code=303)

    if not prompt_md or not correct_answer:
        flash_message(request, "danger", "Nội dung câu hỏi và đáp án đúng không được để trống.")
        return RedirectResponse(url=f"/instructor/questions/{question.id}/edit", status_code=303)

    options_json = _extract_options_from_form(form, q_type)
    if q_type != "fill_in_code":
        if not options_json or len(options_json) < 2:
            flash_message(request, "danger", "Câu hỏi trắc nghiệm cần ít nhất 2 phương án lựa chọn.")
            return RedirectResponse(url=f"/instructor/questions/{question.id}/edit", status_code=303)
        valid_keys = {opt["key"] for opt in options_json}
        correct_answer = correct_answer.upper()
        if correct_answer not in valid_keys:
            flash_message(request, "danger", f"Đáp án đúng '{correct_answer}' không khớp với các phương án đã nhập.")
            return RedirectResponse(url=f"/instructor/questions/{question.id}/edit", status_code=303)
        for opt in options_json:
            if opt["key"] == correct_answer:
                opt["distractor_error_type"] = None

    question.question_type = q_type
    question.skill_dimension = q_skill
    question.difficulty_weight = q_weight
    question.prompt_md = prompt_md
    question.code_snippet = code_snippet
    question.options_json = options_json
    question.correct_answer = correct_answer
    question.explanation_md = explanation_md
    question.primary_error_type = q_err
    db.commit()

    flash_message(request, "success", f"Đã cập nhật câu hỏi #{question.id} của chủ đề {topic.code}.")
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


@router.post("/questions/{question_id}/delete")
def delete_question(
    request: Request,
    question_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    question, topic, _ = _get_manageable_question(question_id, instructor, db)
    db.query(StudentItemState).filter(StudentItemState.question_id == question.id).delete(
        synchronize_session=False
    )
    db.delete(question)
    db.commit()
    flash_message(request, "info", f"Đã xóa câu hỏi #{question_id} khỏi chủ đề {topic.code}.")
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


# ---------------------------------------------------------------------------
# Chặng 3: CRUD Bài tập Thực hành Gõ Code kiểu CodeLearn & Bộ Test Cases
# ---------------------------------------------------------------------------
def _extract_test_cases_from_form(form: Any) -> list[dict[str, Any]]:
    inputs = form.getlist("tc_input")
    expecteds = form.getlist("tc_expected")
    descs = form.getlist("tc_description")
    hiddens = form.getlist("tc_hidden_flag")

    row_count = max(len(inputs), len(expecteds))
    extracted: list[dict[str, Any]] = []
    for idx in range(row_count):
        inp = str(inputs[idx] if idx < len(inputs) else "").replace("\r\n", "\n").strip()
        exp = str(expecteds[idx] if idx < len(expecteds) else "").replace("\r\n", "\n").strip()
        desc = str(descs[idx] if idx < len(descs) else "").strip()[:255]
        hid_raw = str(hiddens[idx] if idx < len(hiddens) else "0").strip()
        if not inp and not exp:
            continue
        extracted.append(
            {
                "input_data": inp,
                "expected_output": exp,
                "description": desc or f"Test Case #{len(extracted) + 1}",
                "is_hidden": hid_raw == "1",
                "order_index": len(extracted) + 1,
            }
        )
    return extracted


@router.get("/topics/{topic_id}/coding/new")
def new_coding_exercise_page(
    request: Request,
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    default_test_cases = [
        {"input_data": "print(solve(10))", "expected_output": "20", "description": "Trường hợp cơ bản", "is_hidden": False},
        {"input_data": "print(solve(0))", "expected_output": "0", "description": "Giá trị biên 0", "is_hidden": True},
    ]
    return templates.TemplateResponse(
        request=request,
        name="instructor/coding_form.html",
        context={
            "user": instructor,
            "course": course,
            "topic": topic,
            "exercise": None,
            "test_cases": default_test_cases,
            "error_labels": ERROR_TYPE_LABELS,
            "difficulty_labels": DIFFICULTY_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/topics/{topic_id}/coding/create")
async def create_coding_exercise(
    request: Request,
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, _ = _get_manageable_topic(topic_id, instructor, db)
    form = await request.form()

    title = str(form.get("title") or "").strip()
    problem_md = str(form.get("problem_md") or "").strip()
    starter_code = str(form.get("starter_code") or "").replace("\r\n", "\n")
    solution_code = str(form.get("solution_code") or "").replace("\r\n", "\n") or None
    difficulty_weight = max(1, min(3, int(form.get("difficulty_weight") or 2)))
    primary_error_type = str(form.get("primary_error_type") or "application").strip()
    time_limit_sec = max(1, min(15, int(form.get("time_limit_sec") or 3)))
    hint_level_1 = str(form.get("hint_level_1") or "").strip() or None
    hint_level_2 = str(form.get("hint_level_2") or "").strip() or None

    if not title or not problem_md or primary_error_type not in ERROR_TYPES:
        flash_message(request, "danger", "Tiêu đề, đề bài Markdown và nhóm lỗi trọng tâm không hợp lệ.")
        return RedirectResponse(url=f"/instructor/topics/{topic.id}/coding/new", status_code=303)

    tc_rows = _extract_test_cases_from_form(form)
    if not tc_rows:
        flash_message(request, "danger", "Bài tập thực hành gõ code cần có ít nhất 1 Test Case chấm điểm.")
        return RedirectResponse(url=f"/instructor/topics/{topic.id}/coding/new", status_code=303)

    exercise = CodingExercise(
        topic_id=topic.id,
        title=title,
        problem_md=problem_md,
        starter_code=starter_code,
        solution_code=solution_code,
        difficulty_weight=difficulty_weight,
        hint_level_1=hint_level_1,
        hint_level_2=hint_level_2,
        primary_error_type=primary_error_type,
        time_limit_sec=time_limit_sec,
    )
    db.add(exercise)
    db.flush()

    for tc in tc_rows:
        db.add(
            CodingTestCase(
                exercise_id=exercise.id,
                input_data=tc["input_data"],
                expected_output=tc["expected_output"],
                description=tc["description"],
                is_hidden=tc["is_hidden"],
                order_index=tc["order_index"],
            )
        )
    db.commit()

    flash_message(
        request,
        "success",
        f"Đã tạo bài tập gõ code '{exercise.title}' với {len(tc_rows)} Test Cases cho chủ đề {topic.code}.",
    )
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


@router.get("/coding/{exercise_id}/edit")
def edit_coding_exercise_page(
    request: Request,
    exercise_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    exercise, topic, course = _get_manageable_exercise(exercise_id, instructor, db)
    ordered_cases = sorted(exercise.test_cases, key=lambda tc: (tc.order_index, tc.id))
    return templates.TemplateResponse(
        request=request,
        name="instructor/coding_form.html",
        context={
            "user": instructor,
            "course": course,
            "topic": topic,
            "exercise": exercise,
            "test_cases": ordered_cases,
            "error_labels": ERROR_TYPE_LABELS,
            "difficulty_labels": DIFFICULTY_LABELS,
            "flashes": pop_flashes(request),
        },
    )


@router.post("/coding/{exercise_id}/update")
async def update_coding_exercise(
    request: Request,
    exercise_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    exercise, topic, _ = _get_manageable_exercise(exercise_id, instructor, db)
    form = await request.form()

    title = str(form.get("title") or "").strip()
    problem_md = str(form.get("problem_md") or "").strip()
    starter_code = str(form.get("starter_code") or "").replace("\r\n", "\n")
    solution_code = str(form.get("solution_code") or "").replace("\r\n", "\n") or None
    difficulty_weight = max(1, min(3, int(form.get("difficulty_weight") or 2)))
    primary_error_type = str(form.get("primary_error_type") or "application").strip()
    time_limit_sec = max(1, min(15, int(form.get("time_limit_sec") or 3)))
    hint_level_1 = str(form.get("hint_level_1") or "").strip() or None
    hint_level_2 = str(form.get("hint_level_2") or "").strip() or None

    if not title or not problem_md or primary_error_type not in ERROR_TYPES:
        flash_message(request, "danger", "Thông tin bài tập gõ code không hợp lệ.")
        return RedirectResponse(url=f"/instructor/coding/{exercise.id}/edit", status_code=303)

    tc_rows = _extract_test_cases_from_form(form)
    if not tc_rows:
        flash_message(request, "danger", "Bài tập cần có ít nhất 1 Test Case chấm điểm.")
        return RedirectResponse(url=f"/instructor/coding/{exercise.id}/edit", status_code=303)

    exercise.title = title
    exercise.problem_md = problem_md
    exercise.starter_code = starter_code
    exercise.solution_code = solution_code
    exercise.difficulty_weight = difficulty_weight
    exercise.primary_error_type = primary_error_type
    exercise.time_limit_sec = time_limit_sec
    exercise.hint_level_1 = hint_level_1
    exercise.hint_level_2 = hint_level_2

    db.query(CodingTestCase).filter(CodingTestCase.exercise_id == exercise.id).delete()
    db.flush()
    for tc in tc_rows:
        db.add(
            CodingTestCase(
                exercise_id=exercise.id,
                input_data=tc["input_data"],
                expected_output=tc["expected_output"],
                description=tc["description"],
                is_hidden=tc["is_hidden"],
                order_index=tc["order_index"],
            )
        )
    db.commit()

    flash_message(
        request,
        "success",
        f"Đã cập nhật bài tập gõ code '{exercise.title}' ({len(tc_rows)} Test Cases).",
    )
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


@router.post("/coding/{exercise_id}/delete")
def delete_coding_exercise(
    request: Request,
    exercise_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    exercise, topic, _ = _get_manageable_exercise(exercise_id, instructor, db)
    db.query(StudentItemState).filter(StudentItemState.exercise_id == exercise.id).delete(
        synchronize_session=False
    )
    ex_title = exercise.title
    db.delete(exercise)
    db.commit()
    flash_message(request, "info", f"Đã xóa bài tập gõ code '{ex_title}'.")
    return RedirectResponse(url=f"/instructor/topics/{topic.id}", status_code=303)


@router.get("/import")
def import_curriculum_page(
    request: Request,
    instructor: User = Depends(require_roles("instructor", "admin")),
):
    sample_snippet = {
        "code": "PY-ALGO",
        "title": "Thuật toán & Cấu trúc dữ liệu với Python",
        "description": "Khóa học minh họa định dạng Import JSON chuẩn của SmartLearn",
        "is_published": True,
        "topics": [
            {
                "code": "A1",
                "title": "Độ phức tạp Big-O & Mảng",
                "order_index": 1,
                "prerequisites": ["PY-BASIC:T4"],
                "lessons": [
                    {
                        "title": "Bài 1: Phân tích thời gian chạy O(n)",
                        "order_index": 1,
                        "estimated_minutes": 10,
                        "content_md": "# Phân tích độ phức tạp\n\n```python\ndef linear_sum(arr: list[int]) -> int:\n    return sum(arr)\n```",
                    }
                ],
            }
        ],
    }
    return templates.TemplateResponse(
        request=request,
        name="instructor/import_json.html",
        context={
            "user": instructor,
            "sample_json_str": json.dumps(sample_snippet, ensure_ascii=False, indent=2),
            "flashes": pop_flashes(request),
        },
    )


@router.post("/import")
async def import_curriculum_submit(
    request: Request,
    json_file: Optional[UploadFile] = File(None),
    json_text: Optional[str] = Form(None),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    raw_payload: Optional[str] = None
    if json_file is not None and json_file.filename:
        raw_bytes = await json_file.read(app_config.MAX_UPLOAD_SIZE_BYTES + 1)
        if len(raw_bytes) > app_config.MAX_UPLOAD_SIZE_BYTES:
            max_mb = round(app_config.MAX_UPLOAD_SIZE_BYTES / (1024 * 1024), 1)
            flash_message(request, "danger", f"Tệp tải lên vượt quá giới hạn tối đa ({max_mb} MB).")
            return RedirectResponse(url="/instructor/import", status_code=303)
        try:
            raw_payload = raw_bytes.decode("utf-8-sig")
        except UnicodeDecodeError:
            flash_message(request, "danger", "Tệp tải lên phải được mã hóa chuẩn UTF-8.")
            return RedirectResponse(url="/instructor/import", status_code=303)
    elif json_text and json_text.strip():
        if len(json_text.encode("utf-8")) > app_config.MAX_UPLOAD_SIZE_BYTES:
            max_mb = round(app_config.MAX_UPLOAD_SIZE_BYTES / (1024 * 1024), 1)
            flash_message(request, "danger", f"Nội dung JSON vượt quá giới hạn tối đa ({max_mb} MB).")
            return RedirectResponse(url="/instructor/import", status_code=303)
        raw_payload = json_text.strip()

    if not raw_payload:
        flash_message(request, "warning", "Vui lòng chọn tệp .json hoặc dán nội dung JSON học liệu.")
        return RedirectResponse(url="/instructor/import", status_code=303)

    try:
        stats = import_curriculum_json(
            db,
            raw_payload,
            instructor_id=instructor.id,
            allow_overwrite_others=(instructor.role == "admin"),
        )
    except CurriculumImportError as exc:
        flash_message(request, "danger", f"Lỗi Import JSON: {exc}")
        return RedirectResponse(url="/instructor/import", status_code=303)

    flash_message(
        request,
        "success",
        (
            f"Import JSON thành công! Khóa học (+{stats['courses_created']} mới, {stats['courses_updated']} cập nhật), "
            f"Chủ đề (+{stats['topics_created']} mới, {stats['topics_updated']} cập nhật), "
            f"Cạnh DAG (+{stats['prerequisites_created']}), "
            f"Bài giảng (+{stats['lessons_created']} mới, {stats['lessons_updated']} cập nhật), "
            f"Câu hỏi (+{stats['questions_created']}), Bài tập Code (+{stats['exercises_created']})."
        ),
    )
    return RedirectResponse(url="/instructor", status_code=303)


@router.post("/import/sample")
def import_builtin_sample(
    request: Request,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    if not SAMPLE_CURRICULUM_PATH.exists():
        flash_message(request, "danger", "Không tìm thấy tệp sample_curriculum.json trên hệ thống.")
        return RedirectResponse(url="/instructor/import", status_code=303)

    stats = load_curriculum_file(
        db,
        SAMPLE_CURRICULUM_PATH,
        instructor_id=instructor.id,
        allow_overwrite_others=(instructor.role == "admin"),
    )
    flash_message(
        request,
        "success",
        (
            f"Đã đồng bộ bộ học liệu chuẩn (PY-BASIC → PY-OOP): "
            f"+{stats['courses_created']} khóa mới ({stats['courses_updated']} cập nhật), "
            f"+{stats['topics_created']} chủ đề mới, +{stats['lessons_created']} bài giảng mới."
        ),
    )
    return RedirectResponse(url="/instructor", status_code=303)


@router.get("/import/sample.json")
def download_sample_json(
    instructor: User = Depends(require_roles("instructor", "admin")),
):
    content = SAMPLE_CURRICULUM_PATH.read_text(encoding="utf-8")
    return Response(
        content=content,
        media_type="application/json; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="smartlearn_sample_curriculum.json"'},
    )


@router.get("/courses/{course_id}/export.json")
def export_course_json(
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    exported = export_course_to_dict(db, course.id)
    json_bytes = json.dumps(exported, ensure_ascii=False, indent=2).encode("utf-8")
    filename = f"{course.code.lower()}_curriculum.json"
    return Response(
        content=json_bytes,
        media_type="application/json; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
