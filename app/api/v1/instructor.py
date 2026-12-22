import json
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app import config as app_config
from app.database import get_db
from app.hardening import analytics_cache
from app.models import (
    AssessmentAttempt,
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
from app.routers.instructor import (
    _get_manageable_course,
    _get_manageable_exercise,
    _get_manageable_lesson,
    _get_manageable_question,
    _get_manageable_topic,
)
from app.schemas.instructor import (
    CodingExerciseUpsertRequest,
    CourseUpsertRequest,
    CurriculumJsonTextImportRequest,
    LessonUpsertRequest,
    PrerequisiteEdgeCreateRequest,
    QuestionUpsertRequest,
    TopicCreateRequest,
    TopicUpdateRequest,
)
from app.security import require_roles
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

router = APIRouter(prefix="/instructor", tags=["api-v1-instructor"])


def _normalize_question_options(
    payload: QuestionUpsertRequest,
) -> tuple[Optional[list[dict[str, Optional[str]]]], str]:
    q_type = payload.question_type.strip()
    q_skill = payload.skill_dimension.strip()
    q_err = payload.primary_error_type.strip()
    prompt_md = payload.prompt_md.strip()
    correct_answer = payload.correct_answer.strip()

    if q_type not in QUESTION_TYPES or q_skill not in SKILL_DIMENSIONS or q_err not in ERROR_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Loại câu hỏi, chiều kỹ năng hoặc nhãn lỗi sai không hợp lệ.",
        )

    if not prompt_md or not correct_answer:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nội dung câu hỏi và đáp án đúng không được để trống.",
        )

    if q_type == "fill_in_code":
        return None, correct_answer

    options_json: list[dict[str, Optional[str]]] = []
    for opt in payload.options:
        key = opt.key.strip().upper()
        txt = opt.text.strip()
        err = (opt.distractor_error_type or "").strip()
        if key in ("A", "B", "C", "D") and txt:
            options_json.append(
                {
                    "key": key,
                    "text": txt,
                    "distractor_error_type": err if err in ERROR_TYPES else None,
                }
            )

    if len(options_json) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Câu hỏi trắc nghiệm cần nhập ít nhất 2 phương án lựa chọn.",
        )

    valid_keys = {opt["key"] for opt in options_json if opt["key"]}
    correct_upper = correct_answer.upper()
    if correct_upper not in valid_keys:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Đáp án đúng '{correct_upper}' phải nằm trong các phương án đã nhập ({', '.join(sorted(k for k in valid_keys if k))}).",
        )

    for opt in options_json:
        if opt["key"] == correct_upper:
            opt["distractor_error_type"] = None

    return options_json, correct_upper


def _normalize_test_cases(payload: CodingExerciseUpsertRequest) -> list[dict[str, Any]]:
    extracted: list[dict[str, Any]] = []
    for tc in payload.test_cases:
        inp = tc.input_data.replace("\r\n", "\n").strip()
        exp = tc.expected_output.replace("\r\n", "\n").strip()
        desc = tc.description.strip()[:255]
        if not inp and not exp:
            continue
        extracted.append(
            {
                "input_data": inp,
                "expected_output": exp,
                "description": desc or f"Test Case #{len(extracted) + 1}",
                "is_hidden": bool(tc.is_hidden),
                "order_index": len(extracted) + 1,
            }
        )
    if not extracted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bài tập thực hành gõ code cần có ít nhất 1 Test Case chấm điểm.",
        )
    return extracted


def _get_cached_instructor_course_analytics(db: Session, course: Course) -> dict[str, Any]:
    ttl = app_config.ANALYTICS_CACHE_TTL_SEC
    if ttl <= 0:
        return get_instructor_course_analytics(db, course)

    # Khóa cache gắn chữ ký trạng thái mới nhất để dữ liệu tự làm mới ngay khi có bài nộp mới
    enr_cnt = (
        db.query(func.count(CourseEnrollment.id))
        .filter(CourseEnrollment.course_id == course.id)
        .scalar()
        or 0
    )
    last_attempt = (
        db.query(func.max(AssessmentAttempt.id))
        .filter(AssessmentAttempt.course_id == course.id)
        .scalar()
        or 0
    )
    last_progress = (
        db.query(func.count(StudentLessonProgress.id))
        .join(Lesson, StudentLessonProgress.lesson_id == Lesson.id)
        .join(Topic, Lesson.topic_id == Topic.id)
        .filter(Topic.course_id == course.id, StudentLessonProgress.is_completed.is_(True))
        .scalar()
        or 0
    )
    cache_key = (
        "inst_course_analytics",
        id(db.get_bind()),
        course.id,
        int(enr_cnt),
        int(last_attempt),
        int(last_progress),
    )
    cached = analytics_cache.get(cache_key)
    if cached is not None:
        return cached

    computed = get_instructor_course_analytics(db, course)
    analytics_cache.set(cache_key, computed, ttl_sec=ttl)
    return computed


# ---------------------------------------------------------------------------
# 1. Dashboard Giảng viên & CRUD Khóa học
# ---------------------------------------------------------------------------
@router.get("/dashboard")
def api_instructor_dashboard(
    course_id: Optional[int] = Query(default=None),
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    query = db.query(Course)
    if instructor.role != "admin":
        query = query.filter(Course.instructor_id == instructor.id)
    courses = query.order_by(Course.id.asc()).all()

    selected_cid = course_id if any(c.id == course_id for c in courses) else None
    if selected_cid is None and courses:
        selected_cid = courses[0].id

    course_ids = [c.id for c in courses]
    topic_counts = (
        {
            cid: int(cnt)
            for cid, cnt in db.query(Topic.course_id, func.count(Topic.id))
            .filter(Topic.course_id.in_(course_ids))
            .group_by(Topic.course_id)
            .all()
        }
        if course_ids
        else {}
    )
    lesson_counts = (
        {
            cid: int(cnt)
            for cid, cnt in db.query(Topic.course_id, func.count(Lesson.id))
            .join(Lesson, Lesson.topic_id == Topic.id)
            .filter(Topic.course_id.in_(course_ids))
            .group_by(Topic.course_id)
            .all()
        }
        if course_ids
        else {}
    )
    question_counts = (
        {
            cid: int(cnt)
            for cid, cnt in db.query(Topic.course_id, func.count(Question.id))
            .join(Question, Question.topic_id == Topic.id)
            .filter(Topic.course_id.in_(course_ids))
            .group_by(Topic.course_id)
            .all()
        }
        if course_ids
        else {}
    )
    exercise_counts = (
        {
            cid: int(cnt)
            for cid, cnt in db.query(Topic.course_id, func.count(CodingExercise.id))
            .join(CodingExercise, CodingExercise.topic_id == Topic.id)
            .filter(Topic.course_id.in_(course_ids))
            .group_by(Topic.course_id)
            .all()
        }
        if course_ids
        else {}
    )
    enrollment_counts = (
        {
            cid: int(cnt)
            for cid, cnt in db.query(CourseEnrollment.course_id, func.count(CourseEnrollment.id))
            .filter(CourseEnrollment.course_id.in_(course_ids))
            .group_by(CourseEnrollment.course_id)
            .all()
        }
        if course_ids
        else {}
    )

    course_cards: list[dict[str, Any]] = []
    total_topics = 0
    total_lessons = 0
    total_students = 0
    selected_analytics: Optional[dict[str, Any]] = None

    for c in courses:
        t_cnt = topic_counts.get(c.id, 0)
        l_count = lesson_counts.get(c.id, 0)
        q_count = question_counts.get(c.id, 0)
        ex_count = exercise_counts.get(c.id, 0)
        enr_count = enrollment_counts.get(c.id, 0)

        c_analytics = _get_cached_instructor_course_analytics(db, c)
        if c.id == selected_cid:
            selected_analytics = c_analytics

        total_topics += t_cnt
        total_lessons += l_count
        total_students += c_analytics["overview"]["student_count"]

        course_cards.append(
            {
                "id": c.id,
                "code": c.code,
                "title": c.title,
                "description": c.description,
                "is_published": c.is_published,
                "instructor_id": c.instructor_id,
                "topic_count": t_cnt,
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

    return {
        "summary": {
            "course_count": len(courses),
            "published_count": sum(1 for c in courses if c.is_published),
            "topic_count": total_topics,
            "lesson_count": total_lessons,
            "enrollment_count": total_students,
        },
        "courses": course_cards,
        "selected_course_id": selected_cid,
        "selected_analytics": selected_analytics,
    }


@router.post("/courses", status_code=status.HTTP_201_CREATED)
def api_create_course(
    payload: CourseUpsertRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    code_clean = payload.code.strip().upper()
    title_clean = payload.title.strip()
    if len(code_clean) < 2 or not title_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã khóa học (tối thiểu 2 ký tự) và tên khóa học không được để trống.",
        )

    if db.query(Course).filter(Course.code == code_clean).first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Mã khóa học '{code_clean}' đã tồn tại trong hệ thống.",
        )

    course = Course(
        code=code_clean,
        title=title_clean,
        description=(payload.description or "").strip() or None,
        instructor_id=instructor.id,
        is_published=bool(payload.is_published),
    )
    db.add(course)
    db.commit()
    db.refresh(course)
    return {
        "message": f"Đã tạo khóa học '{course.code} – {course.title}'.",
        "course": {
            "id": course.id,
            "code": course.code,
            "title": course.title,
            "description": course.description,
            "is_published": course.is_published,
        },
    }


@router.get("/courses/{course_id}")
def api_instructor_course_detail(
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    all_courses_map = {c.id: c for c in db.query(Course).all()}
    all_topics = (
        db.query(Topic)
        .order_by(Topic.course_id.asc(), Topic.order_index.asc(), Topic.id.asc())
        .all()
    )
    all_topics_map = {t.id: t for t in all_topics}
    all_prereq_rows = db.query(TopicPrerequisite).all()

    course_topics = [t for t in all_topics if t.course_id == course.id]
    course_topic_ids = {t.id for t in course_topics}

    internal_edges = [
        (r.prerequisite_topic_id, r.topic_id)
        for r in all_prereq_rows
        if r.prerequisite_topic_id in course_topic_ids and r.topic_id in course_topic_ids
    ]
    incoming_rows = [r for r in all_prereq_rows if r.topic_id in course_topic_ids]

    ordered_ids = topological_sort(
        nodes=course_topic_ids,
        edges=internal_edges,
        priority_key=lambda tid: (all_topics_map[tid].order_index, tid),
    )
    ordered_topics = [all_topics_map[tid] for tid in ordered_ids]

    global_edges = [(r.prerequisite_topic_id, r.topic_id) for r in all_prereq_rows]
    blocking_scores = compute_blocking_factors(
        nodes=[t.id for t in all_topics],
        edges=global_edges,
    )

    prereqs_by_topic: dict[int, list[dict[str, Any]]] = {t.id: [] for t in ordered_topics}
    dag_nodes: list[dict[str, Any]] = []
    dag_edges: list[dict[str, Any]] = []
    ext_added: set[int] = set()

    for r in incoming_rows:
        src = all_topics_map.get(r.prerequisite_topic_id)
        if not src:
            continue
        src_course = all_courses_map.get(src.course_id)
        is_ext = src.course_id != course.id
        label = src.code if not is_ext else f"{src_course.code if src_course else '?'}:{src.code}"
        prereqs_by_topic[r.topic_id].append(
            {
                "edge_id": r.id,
                "topic_id": src.id,
                "code": src.code,
                "title": src.title,
                "label": label,
                "is_external": is_ext,
            }
        )
        if is_ext and src.id not in ext_added:
            dag_nodes.append(
                {
                    "id": str(src.id),
                    "topic_id": src.id,
                    "course_id": src.course_id,
                    "code": label,
                    "title": src.title,
                    "topo_rank": 0,
                    "is_external": True,
                }
            )
            ext_added.add(src.id)
        dag_edges.append(
            {
                "id": f"edge-{r.id}",
                "edge_id": r.id,
                "source": str(r.prerequisite_topic_id),
                "target": str(r.topic_id),
                "is_external": is_ext,
            }
        )

    topic_rows: list[dict[str, Any]] = []
    for rank, t in enumerate(ordered_topics, start=1):
        l_cnt = db.query(Lesson).filter(Lesson.topic_id == t.id).count()
        q_cnt = db.query(Question).filter(Question.topic_id == t.id).count()
        ex_cnt = db.query(CodingExercise).filter(CodingExercise.topic_id == t.id).count()
        b_score = round(float(blocking_scores.get(t.id, 0.0)), 4)

        dag_nodes.append(
            {
                "id": str(t.id),
                "topic_id": t.id,
                "course_id": course.id,
                "code": t.code,
                "title": t.title,
                "topo_rank": rank,
                "blocking_b": b_score,
                "is_external": False,
            }
        )

        topic_rows.append(
            {
                "topo_rank": rank,
                "id": t.id,
                "code": t.code,
                "title": t.title,
                "description": t.description,
                "order_index": t.order_index,
                "blocking_b": b_score,
                "lesson_count": l_cnt,
                "question_count": q_cnt,
                "exercise_count": ex_cnt,
                "prerequisites": prereqs_by_topic.get(t.id, []),
            }
        )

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
                    "course_id": t.course_id,
                    "course_code": t_course.code,
                    "is_same_course": t.course_id == course.id,
                    "display": f"{prefix}{t.code} – {t.title}",
                }
            )

    return {
        "course": {
            "id": course.id,
            "code": course.code,
            "title": course.title,
            "description": course.description,
            "is_published": course.is_published,
            "instructor_id": course.instructor_id,
        },
        "topics": topic_rows,
        "candidate_prereq_topics": candidate_prereq_topics,
        "dag": {
            "nodes": dag_nodes,
            "edges": dag_edges,
        },
        "next_order_index": len(ordered_topics) + 1,
    }


@router.put("/courses/{course_id}")
def api_update_course(
    course_id: int,
    payload: CourseUpsertRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    code_clean = payload.code.strip().upper()
    title_clean = payload.title.strip()
    if len(code_clean) < 2 or not title_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã khóa học và tiêu đề không hợp lệ.",
        )

    dup = db.query(Course).filter(Course.code == code_clean, Course.id != course.id).first()
    if dup:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Mã khóa học '{code_clean}' đã được sử dụng bởi khóa học khác.",
        )

    course.code = code_clean
    course.title = title_clean
    course.description = (payload.description or "").strip() or None
    course.is_published = bool(payload.is_published)
    db.commit()
    return {
        "message": f"Đã cập nhật thông tin khóa học '{course.code}'.",
        "course": {
            "id": course.id,
            "code": course.code,
            "title": course.title,
            "description": course.description,
            "is_published": course.is_published,
        },
    }


@router.post("/courses/{course_id}/toggle-publish")
def api_toggle_publish_course(
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    course.is_published = not course.is_published
    db.commit()
    label = "Xuất bản" if course.is_published else "Chuyển về Bản nháp"
    return {
        "message": f"Đã {label} khóa học '{course.code}'.",
        "course_id": course.id,
        "is_published": course.is_published,
    }


@router.delete("/courses/{course_id}")
def api_delete_course(
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    topic_ids = [row[0] for row in db.query(Topic.id).filter(Topic.course_id == course.id).all()]
    if topic_ids:
        lesson_ids = [
            row[0] for row in db.query(Lesson.id).filter(Lesson.topic_id.in_(topic_ids)).all()
        ]
        if lesson_ids:
            db.query(StudentLessonProgress).filter(
                StudentLessonProgress.lesson_id.in_(lesson_ids)
            ).delete(synchronize_session=False)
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
    return {"message": f"Đã xóa khóa học '{course_code}' và toàn bộ học liệu trực thuộc."}


# ---------------------------------------------------------------------------
# 2. Analytics Lớp học của Khóa học
# ---------------------------------------------------------------------------
@router.get("/courses/{course_id}/analytics")
def api_instructor_course_analytics_detail(
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    analytics = _get_cached_instructor_course_analytics(db, course)

    manageable_query = db.query(Course)
    if instructor.role != "admin":
        manageable_query = manageable_query.filter(Course.instructor_id == instructor.id)
    sibling_courses = manageable_query.order_by(Course.id.asc()).all()

    return {
        "course": {
            "id": course.id,
            "code": course.code,
            "title": course.title,
            "is_published": course.is_published,
        },
        "sibling_courses": [
            {"id": c.id, "code": c.code, "title": c.title} for c in sibling_courses
        ],
        "analytics": analytics,
    }


# ---------------------------------------------------------------------------
# 3. CRUD Chủ đề & Cạnh Tiên quyết DAG (tương thích React Flow)
# ---------------------------------------------------------------------------
@router.post("/courses/{course_id}/topics", status_code=status.HTTP_201_CREATED)
def api_create_topic(
    course_id: int,
    payload: TopicCreateRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    code_clean = payload.code.strip().upper()
    title_clean = payload.title.strip()
    if not code_clean or not title_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã chủ đề và tên chủ đề không được để trống.",
        )

    exists = (
        db.query(Topic)
        .filter(Topic.course_id == course.id, Topic.code == code_clean)
        .first()
    )
    if exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Mã chủ đề '{code_clean}' đã tồn tại trong khóa học '{course.code}'.",
        )

    new_topic = Topic(
        course_id=course.id,
        code=code_clean,
        title=title_clean,
        description=(payload.description or "").strip() or None,
        order_index=payload.order_index,
    )
    db.add(new_topic)
    db.flush()

    all_topics = db.query(Topic).all()
    all_courses = {c.id: c.code for c in db.query(Course).all()}
    label_lookup = {
        t.id: t.code
        if t.course_id == course.id
        else f"{all_courses.get(t.course_id, '?')}:{t.code}"
        for t in all_topics
    }
    existing_edges = [
        (r.prerequisite_topic_id, r.topic_id) for r in db.query(TopicPrerequisite).all()
    ]

    for prereq_id in dict.fromkeys(payload.prerequisite_ids):
        prereq_topic = db.get(Topic, prereq_id)
        if not prereq_topic:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Không tìm thấy chủ đề tiên quyết ID={prereq_id}.",
            )

        is_valid, _, err_msg = validate_edge_addition(
            existing_edges=existing_edges,
            prerequisite_topic_id=prereq_id,
            topic_id=new_topic.id,
            nodes=[t.id for t in all_topics],
            label_lookup=label_lookup,
        )
        if not is_valid:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=err_msg or "Cạnh tiên quyết không hợp lệ.",
            )

        db.add(TopicPrerequisite(prerequisite_topic_id=prereq_id, topic_id=new_topic.id))
        existing_edges.append((prereq_id, new_topic.id))

    db.commit()
    db.refresh(new_topic)
    return {
        "message": f"Đã thêm chủ đề '{new_topic.code} – {new_topic.title}' vào đồ thị DAG.",
        "topic": {
            "id": new_topic.id,
            "code": new_topic.code,
            "title": new_topic.title,
            "order_index": new_topic.order_index,
        },
    }


@router.put("/topics/{topic_id}")
def api_update_topic(
    topic_id: int,
    payload: TopicUpdateRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, course = _get_manageable_topic(topic_id, instructor, db)
    code_clean = payload.code.strip().upper()
    title_clean = payload.title.strip()
    if not code_clean or not title_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã chủ đề và tên chủ đề không được để trống.",
        )

    dup = (
        db.query(Topic)
        .filter(
            Topic.course_id == course.id,
            Topic.code == code_clean,
            Topic.id != topic.id,
        )
        .first()
    )
    if dup:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Mã chủ đề '{code_clean}' đã tồn tại trong khóa học này.",
        )

    topic.code = code_clean
    topic.title = title_clean
    topic.description = (payload.description or "").strip() or None
    topic.order_index = payload.order_index
    db.commit()
    return {
        "message": f"Đã cập nhật chủ đề '{topic.code} – {topic.title}'.",
        "topic": {
            "id": topic.id,
            "code": topic.code,
            "title": topic.title,
            "description": topic.description,
            "order_index": topic.order_index,
        },
    }


@router.delete("/topics/{topic_id}")
def api_delete_topic(
    topic_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, _ = _get_manageable_topic(topic_id, instructor, db)
    lesson_ids = [row[0] for row in db.query(Lesson.id).filter(Lesson.topic_id == topic.id).all()]
    if lesson_ids:
        db.query(StudentLessonProgress).filter(
            StudentLessonProgress.lesson_id.in_(lesson_ids)
        ).delete(synchronize_session=False)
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
    return {"message": f"Đã xóa chủ đề '{t_code}' và các cạnh tiên quyết liên quan."}


@router.post("/courses/{course_id}/prerequisites", status_code=status.HTTP_201_CREATED)
def api_add_prerequisite_edge(
    course_id: int,
    payload: PrerequisiteEdgeCreateRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    target_topic = db.get(Topic, payload.topic_id)
    prereq_topic = db.get(Topic, payload.prerequisite_topic_id)

    if not target_topic or target_topic.course_id != course.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Chủ đề đích không thuộc khóa học hiện tại.",
        )

    if not prereq_topic:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy chủ đề tiên quyết được chọn.",
        )

    all_courses = {c.id: c.code for c in db.query(Course).all()}
    all_topics = db.query(Topic).all()
    label_lookup = {
        t.id: t.code
        if t.course_id == course.id
        else f"{all_courses.get(t.course_id, '?')}:{t.code}"
        for t in all_topics
    }
    existing_edges = [
        (r.prerequisite_topic_id, r.topic_id) for r in db.query(TopicPrerequisite).all()
    ]

    is_valid, _, err_msg = validate_edge_addition(
        existing_edges=existing_edges,
        prerequisite_topic_id=payload.prerequisite_topic_id,
        topic_id=payload.topic_id,
        nodes=[t.id for t in all_topics],
        label_lookup=label_lookup,
    )
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=err_msg or "Không thể thêm cạnh tiên quyết do vi phạm ràng buộc DAG.",
        )

    edge = TopicPrerequisite(
        prerequisite_topic_id=payload.prerequisite_topic_id,
        topic_id=payload.topic_id,
    )
    db.add(edge)
    db.commit()
    db.refresh(edge)
    return {
        "message": f"Đã thiết lập quan hệ tiên quyết: {label_lookup[payload.prerequisite_topic_id]} → {label_lookup[payload.topic_id]}.",
        "edge_id": edge.id,
    }


@router.delete("/courses/{course_id}/prerequisites/{edge_id}")
def api_delete_prerequisite_edge(
    course_id: int,
    edge_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    edge = db.get(TopicPrerequisite, edge_id)
    if not edge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cạnh tiên quyết không tồn tại.",
        )

    target_topic = db.get(Topic, edge.topic_id)
    if not target_topic or target_topic.course_id != course.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Không hợp lệ.")

    db.delete(edge)
    db.commit()
    return {"message": "Đã gỡ bỏ cạnh tiên quyết khỏi đồ thị DAG."}


# ---------------------------------------------------------------------------
# 4. Chi tiết Chủ đề (3 trụ cột: Bài giảng, Câu hỏi, Bài tập Code)
# ---------------------------------------------------------------------------
@router.get("/topics/{topic_id}")
def api_instructor_topic_detail(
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

    prereq_rows = (
        db.query(TopicPrerequisite).filter(TopicPrerequisite.topic_id == topic.id).all()
    )
    prereqs = []
    for r in prereq_rows:
        pt = db.get(Topic, r.prerequisite_topic_id)
        if pt:
            prereqs.append({"id": pt.id, "code": pt.code, "title": pt.title})

    return {
        "course": {"id": course.id, "code": course.code, "title": course.title},
        "topic": {
            "id": topic.id,
            "code": topic.code,
            "title": topic.title,
            "description": topic.description,
            "order_index": topic.order_index,
        },
        "prerequisites": prereqs,
        "meta_options": {
            "question_types": [
                {"key": k, "label": QUESTION_TYPE_LABELS[k]} for k in QUESTION_TYPES
            ],
            "skill_dimensions": [
                {"key": k, "label": SKILL_DIMENSION_LABELS[k]} for k in SKILL_DIMENSIONS
            ],
            "error_types": [
                {"key": k, "short_label": ERROR_TYPE_SHORT_LABELS[k], "label": ERROR_TYPE_LABELS[k]}
                for k in ERROR_TYPES
            ],
            "difficulties": [
                {"weight": w, "label": DIFFICULTY_LABELS[w]} for w in (1, 2, 3)
            ],
        },
        "lessons": [
            {
                "id": l_item.id,
                "title": l_item.title,
                "content_md": l_item.content_md,
                "order_index": l_item.order_index,
                "estimated_minutes": l_item.estimated_minutes,
            }
            for l_item in lessons
        ],
        "questions": [
            {
                "id": q.id,
                "question_type": q.question_type,
                "question_type_label": QUESTION_TYPE_LABELS.get(q.question_type, q.question_type),
                "skill_dimension": q.skill_dimension,
                "skill_label": SKILL_DIMENSION_LABELS.get(q.skill_dimension, q.skill_dimension),
                "difficulty_weight": q.difficulty_weight,
                "difficulty_label": DIFFICULTY_LABELS.get(q.difficulty_weight, f"w={q.difficulty_weight}"),
                "primary_error_type": q.primary_error_type,
                "primary_error_short": ERROR_TYPE_SHORT_LABELS.get(
                    q.primary_error_type, q.primary_error_type
                ),
                "prompt_md": q.prompt_md,
                "code_snippet": q.code_snippet,
                "options": normalize_options(q.options_json),
                "correct_answer": q.correct_answer,
                "explanation_md": q.explanation_md,
            }
            for q in questions
        ],
        "exercises": [
            {
                "id": ex.id,
                "title": ex.title,
                "problem_md": ex.problem_md,
                "starter_code": ex.starter_code or "",
                "solution_code": ex.solution_code or "",
                "difficulty_weight": ex.difficulty_weight,
                "difficulty_label": DIFFICULTY_LABELS.get(
                    ex.difficulty_weight, f"w={ex.difficulty_weight}"
                ),
                "primary_error_type": ex.primary_error_type,
                "primary_error_short": ERROR_TYPE_SHORT_LABELS.get(
                    ex.primary_error_type, ex.primary_error_type
                ),
                "time_limit_sec": ex.time_limit_sec,
                "hint_level_1": ex.hint_level_1 or "",
                "hint_level_2": ex.hint_level_2 or "",
                "test_cases": [
                    {
                        "id": tc.id,
                        "input_data": tc.input_data,
                        "expected_output": tc.expected_output,
                        "description": tc.description,
                        "is_hidden": tc.is_hidden,
                        "order_index": tc.order_index,
                    }
                    for tc in sorted(ex.test_cases, key=lambda x: (x.order_index, x.id))
                ],
            }
            for ex in exercises
        ],
    }


@router.post("/topics/{topic_id}/lessons", status_code=status.HTTP_201_CREATED)
def api_create_lesson(
    topic_id: int,
    payload: LessonUpsertRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, _ = _get_manageable_topic(topic_id, instructor, db)
    title_clean = payload.title.strip()
    if not title_clean or not payload.content_md.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tiêu đề và nội dung Markdown của bài giảng không được để trống.",
        )

    lesson = Lesson(
        topic_id=topic.id,
        title=title_clean,
        content_md=payload.content_md,
        order_index=payload.order_index,
        estimated_minutes=max(1, payload.estimated_minutes),
    )
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    return {
        "message": f"Đã tạo bài giảng '{lesson.title}' cho chủ đề {topic.code}.",
        "lesson_id": lesson.id,
    }


@router.put("/lessons/{lesson_id}")
def api_update_lesson(
    lesson_id: int,
    payload: LessonUpsertRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    lesson, _, _ = _get_manageable_lesson(lesson_id, instructor, db)
    title_clean = payload.title.strip()
    if not title_clean or not payload.content_md.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tiêu đề và nội dung Markdown không được để trống.",
        )

    lesson.title = title_clean
    lesson.content_md = payload.content_md
    lesson.order_index = payload.order_index
    lesson.estimated_minutes = max(1, payload.estimated_minutes)
    db.commit()
    return {"message": f"Đã lưu cập nhật bài giảng '{lesson.title}'."}


@router.delete("/lessons/{lesson_id}")
def api_delete_lesson(
    lesson_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    lesson, _, _ = _get_manageable_lesson(lesson_id, instructor, db)
    db.query(StudentLessonProgress).filter(StudentLessonProgress.lesson_id == lesson.id).delete(
        synchronize_session=False
    )
    l_title = lesson.title
    db.delete(lesson)
    db.commit()
    return {"message": f"Đã xóa bài giảng '{l_title}'."}


@router.post("/topics/{topic_id}/questions", status_code=status.HTTP_201_CREATED)
def api_create_question(
    topic_id: int,
    payload: QuestionUpsertRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, _ = _get_manageable_topic(topic_id, instructor, db)
    options_json, correct_answer = _normalize_question_options(payload)
    q_type = payload.question_type.strip()

    question = Question(
        topic_id=topic.id,
        question_type=q_type,
        skill_dimension=payload.skill_dimension.strip(),
        difficulty_weight=max(1, min(3, payload.difficulty_weight)),
        prompt_md=payload.prompt_md.strip(),
        code_snippet=(payload.code_snippet or "").rstrip() or None,
        options_json=options_json,
        correct_answer=correct_answer,
        explanation_md=(payload.explanation_md or "").strip() or None,
        primary_error_type=payload.primary_error_type.strip(),
    )
    db.add(question)
    db.commit()
    db.refresh(question)
    return {
        "message": f"Đã thêm câu hỏi mới ({QUESTION_TYPE_LABELS[q_type]}) vào chủ đề {topic.code}.",
        "question_id": question.id,
    }


@router.put("/questions/{question_id}")
def api_update_question(
    question_id: int,
    payload: QuestionUpsertRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    question, topic, _ = _get_manageable_question(question_id, instructor, db)
    options_json, correct_answer = _normalize_question_options(payload)

    question.question_type = payload.question_type.strip()
    question.skill_dimension = payload.skill_dimension.strip()
    question.difficulty_weight = max(1, min(3, payload.difficulty_weight))
    question.prompt_md = payload.prompt_md.strip()
    question.code_snippet = (payload.code_snippet or "").rstrip() or None
    question.options_json = options_json
    question.correct_answer = correct_answer
    question.explanation_md = (payload.explanation_md or "").strip() or None
    question.primary_error_type = payload.primary_error_type.strip()
    db.commit()
    return {"message": f"Đã cập nhật câu hỏi #{question.id} của chủ đề {topic.code}."}


@router.delete("/questions/{question_id}")
def api_delete_question(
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
    return {"message": f"Đã xóa câu hỏi #{question_id} khỏi chủ đề {topic.code}."}


@router.post("/topics/{topic_id}/coding-exercises", status_code=status.HTTP_201_CREATED)
def api_create_coding_exercise(
    topic_id: int,
    payload: CodingExerciseUpsertRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    topic, _ = _get_manageable_topic(topic_id, instructor, db)
    title_clean = payload.title.strip()
    problem_clean = payload.problem_md.strip()
    err_clean = payload.primary_error_type.strip()
    if not title_clean or not problem_clean or err_clean not in ERROR_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tiêu đề, đề bài Markdown và nhóm lỗi trọng tâm không hợp lệ.",
        )

    tc_rows = _normalize_test_cases(payload)
    exercise = CodingExercise(
        topic_id=topic.id,
        title=title_clean,
        problem_md=problem_clean,
        starter_code=payload.starter_code.replace("\r\n", "\n"),
        solution_code=(payload.solution_code or "").replace("\r\n", "\n") or None,
        difficulty_weight=max(1, min(3, payload.difficulty_weight)),
        hint_level_1=(payload.hint_level_1 or "").strip() or None,
        hint_level_2=(payload.hint_level_2 or "").strip() or None,
        primary_error_type=err_clean,
        time_limit_sec=max(1, min(15, payload.time_limit_sec)),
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
    db.refresh(exercise)
    return {
        "message": f"Đã tạo bài tập gõ code '{exercise.title}' với {len(tc_rows)} Test Cases.",
        "exercise_id": exercise.id,
    }


@router.put("/coding-exercises/{exercise_id}")
def api_update_coding_exercise(
    exercise_id: int,
    payload: CodingExerciseUpsertRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    exercise, _, _ = _get_manageable_exercise(exercise_id, instructor, db)
    title_clean = payload.title.strip()
    problem_clean = payload.problem_md.strip()
    err_clean = payload.primary_error_type.strip()
    if not title_clean or not problem_clean or err_clean not in ERROR_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Thông tin bài tập gõ code không hợp lệ.",
        )

    tc_rows = _normalize_test_cases(payload)
    exercise.title = title_clean
    exercise.problem_md = problem_clean
    exercise.starter_code = payload.starter_code.replace("\r\n", "\n")
    exercise.solution_code = (payload.solution_code or "").replace("\r\n", "\n") or None
    exercise.difficulty_weight = max(1, min(3, payload.difficulty_weight))
    exercise.primary_error_type = err_clean
    exercise.time_limit_sec = max(1, min(15, payload.time_limit_sec))
    exercise.hint_level_1 = (payload.hint_level_1 or "").strip() or None
    exercise.hint_level_2 = (payload.hint_level_2 or "").strip() or None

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
    return {"message": f"Đã cập nhật bài tập gõ code '{exercise.title}' ({len(tc_rows)} Test Cases)."}


@router.delete("/coding-exercises/{exercise_id}")
def api_delete_coding_exercise(
    exercise_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    exercise, _, _ = _get_manageable_exercise(exercise_id, instructor, db)
    db.query(StudentItemState).filter(StudentItemState.exercise_id == exercise.id).delete(
        synchronize_session=False
    )
    ex_title = exercise.title
    db.delete(exercise)
    db.commit()
    return {"message": f"Đã xóa bài tập gõ code '{ex_title}'."}


# ---------------------------------------------------------------------------
# 5. Import / Export JSON Học liệu
# ---------------------------------------------------------------------------
@router.get("/import/template")
def api_import_template(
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
    return {
        "sample_json_str": json.dumps(sample_snippet, ensure_ascii=False, indent=2),
    }


@router.post("/import")
def api_import_curriculum(
    payload: CurriculumJsonTextImportRequest,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    raw_payload = payload.json_text.strip()
    if not raw_payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Nội dung JSON học liệu không được để trống.",
        )

    if len(raw_payload.encode("utf-8")) > app_config.MAX_UPLOAD_SIZE_BYTES:
        max_mb = round(app_config.MAX_UPLOAD_SIZE_BYTES / (1024 * 1024), 1)
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Nội dung JSON vượt quá giới hạn tối đa ({max_mb} MB).",
        )

    try:
        stats = import_curriculum_json(
            db,
            raw_payload,
            instructor_id=instructor.id,
            allow_overwrite_others=(instructor.role == "admin"),
        )
    except CurriculumImportError as exc:
        err_text = str(exc)
        err_status = (
            status.HTTP_403_FORBIDDEN
            if "không có quyền ghi đè" in err_text.lower()
            else status.HTTP_400_BAD_REQUEST
        )
        raise HTTPException(
            status_code=err_status,
            detail=f"Lỗi Import JSON: {exc}",
        ) from exc

    return {
        "message": (
            f"Import JSON thành công! Khóa học (+{stats['courses_created']} mới, {stats['courses_updated']} cập nhật), "
            f"Chủ đề (+{stats['topics_created']} mới, {stats['topics_updated']} cập nhật), "
            f"Bài giảng (+{stats['lessons_created']} mới), Câu hỏi (+{stats['questions_created']}), "
            f"Bài tập Code (+{stats['exercises_created']})."
        ),
        "stats": stats,
    }


@router.post("/import/sample")
def api_import_builtin_sample(
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    if not SAMPLE_CURRICULUM_PATH.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy tệp sample_curriculum.json trên hệ thống.",
        )

    stats = load_curriculum_file(
        db,
        SAMPLE_CURRICULUM_PATH,
        instructor_id=instructor.id,
        allow_overwrite_others=(instructor.role == "admin"),
    )
    return {
        "message": (
            f"Đã đồng bộ bộ học liệu chuẩn (PY-BASIC → PY-OOP): "
            f"+{stats['courses_created']} khóa mới ({stats['courses_updated']} cập nhật)."
        ),
        "stats": stats,
    }


@router.get("/courses/{course_id}/export")
def api_export_course_json(
    course_id: int,
    instructor: User = Depends(require_roles("instructor", "admin")),
    db: Session = Depends(get_db),
):
    course = _get_manageable_course(course_id, instructor, db)
    exported = export_course_to_dict(db, course.id)
    return {
        "filename": f"{course.code.lower()}_curriculum.json",
        "curriculum": exported,
    }
