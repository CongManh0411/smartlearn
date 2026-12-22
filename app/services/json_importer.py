"""
Công cụ Import & Export nhanh học liệu khóa học lập trình từ định dạng JSON.

Hỗ trợ:
- Nhập 1 khóa học đơn lẻ hoặc gói nhiều khóa học (`{"courses": [...]}`)
- Khai báo cạnh tiên quyết nội bộ (`"T1"`) hoặc liên môn (`"PY-BASIC:T4"`)
- Kiểm tra chu trình toàn cục trên đồ thị DAG bằng `dag_validator` trước khi commit (atomic rollback nếu lỗi)
- Idempotent Upsert theo `course.code`, `topic.code`, `lesson.title`, `question.prompt_md`, `exercise.title`
- Xuất (Export) một khóa học bất kỳ ra JSON chuẩn để sao lưu hoặc chỉnh sửa.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Union

from sqlalchemy.orm import Session

from app.models import (
    CodingExercise,
    CodingTestCase,
    Course,
    ERROR_TYPES,
    Lesson,
    QUESTION_TYPES,
    Question,
    SKILL_DIMENSIONS,
    Topic,
    TopicPrerequisite,
)
from app.services.dag_validator import validate_dag


class CurriculumImportError(ValueError):
    """Ngoại lệ khi dữ liệu JSON học liệu sai định dạng hoặc vi phạm ràng buộc DAG."""


def _parse_json_payload(raw_input: Union[str, bytes, dict[str, Any], list[Any]]) -> dict[str, Any]:
    if isinstance(raw_input, (str, bytes)):
        try:
            parsed = json.loads(raw_input)
        except json.JSONDecodeError as exc:
            raise CurriculumImportError(
                f"Cú pháp JSON không hợp lệ tại dòng {exc.lineno}, cột {exc.colno}: {exc.msg}"
            ) from exc
    else:
        parsed = raw_input

    if isinstance(parsed, list):
        return {"courses": parsed}
    if isinstance(parsed, dict):
        if "courses" in parsed:
            if not isinstance(parsed["courses"], list) or not parsed["courses"]:
                raise CurriculumImportError("Trường 'courses' phải là danh sách chứa ít nhất 1 khóa học.")
            return parsed
        if "code" in parsed and "title" in parsed:
            return {"courses": [parsed]}
    raise CurriculumImportError(
        "Cấu trúc JSON không hợp lệ: cần đối tượng khóa học {'code', 'title', 'topics'} hoặc {'courses': [...]}."
    )


def import_curriculum_json(
    db: Session,
    raw_input: Union[str, bytes, dict[str, Any], list[Any]],
    instructor_id: int,
    allow_overwrite_others: bool = False,
    sync_prerequisites: bool = False,
) -> dict[str, int]:
    """
    Nhập học liệu từ JSON vào CSDL trong một giao dịch nguyên tử (atomic transaction).
    Nếu có lỗi dữ liệu hoặc phát hiện chu trình DAG, toàn bộ thay đổi được rollback.
    """
    payload = _parse_json_payload(raw_input)
    courses_data: list[dict[str, Any]] = payload["courses"]
    cross_prereqs_data: list[dict[str, Any]] = payload.get("cross_prerequisites", []) or []

    stats = {
        "courses_created": 0,
        "courses_updated": 0,
        "topics_created": 0,
        "topics_updated": 0,
        "prerequisites_created": 0,
        "lessons_created": 0,
        "lessons_updated": 0,
        "questions_created": 0,
        "exercises_created": 0,
        "test_cases_created": 0,
    }

    # pending_edges lưu (target_course_code, target_topic_code, prereq_ref_str)
    pending_edges: list[tuple[str, str, str]] = []
    # synced_topic_keys lưu các chủ đề khai báo rõ trường 'prerequisites' khi bật sync_prerequisites
    synced_topic_keys: set[tuple[str, str]] = set()

    try:
        for c_idx, c_item in enumerate(courses_data, start=1):
            if not isinstance(c_item, dict):
                raise CurriculumImportError(f"Mục khóa học thứ #{c_idx} không phải là đối tượng JSON.")

            c_code = str(c_item.get("code") or "").strip().upper()
            c_title = str(c_item.get("title") or "").strip()
            if not c_code or not c_title:
                raise CurriculumImportError(f"Khóa học thứ #{c_idx} thiếu 'code' hoặc 'title'.")

            c_desc = c_item.get("description")
            c_pub = bool(c_item.get("is_published", False))

            course = db.query(Course).filter(Course.code == c_code).first()
            if course is None:
                course = Course(
                    code=c_code,
                    title=c_title,
                    description=str(c_desc).strip() if c_desc is not None else None,
                    instructor_id=instructor_id,
                    is_published=c_pub,
                )
                db.add(course)
                db.flush()
                stats["courses_created"] += 1
            else:
                if not allow_overwrite_others and course.instructor_id != instructor_id:
                    raise CurriculumImportError(
                        f"Bạn không có quyền ghi đè khóa học '{c_code}' thuộc giảng viên khác."
                    )
                course.title = c_title
                if c_desc is not None:
                    course.description = str(c_desc).strip()
                if "is_published" in c_item:
                    course.is_published = c_pub
                db.flush()
                stats["courses_updated"] += 1

            topics_data = c_item.get("topics", []) or []
            if not isinstance(topics_data, list):
                raise CurriculumImportError(f"Trường 'topics' của khóa học '{c_code}' phải là danh sách.")

            for t_idx, t_item in enumerate(topics_data, start=1):
                if not isinstance(t_item, dict):
                    raise CurriculumImportError(f"Chủ đề thứ #{t_idx} của khóa '{c_code}' không hợp lệ.")

                t_code = str(t_item.get("code") or "").strip().upper()
                t_title = str(t_item.get("title") or "").strip()
                if not t_code or not t_title:
                    raise CurriculumImportError(f"Chủ đề thứ #{t_idx} của khóa '{c_code}' thiếu 'code' hoặc 'title'.")

                t_desc = t_item.get("description")
                t_order = int(t_item.get("order_index", t_idx))
                t_optional = bool(t_item.get("is_optional", False))

                topic = (
                    db.query(Topic)
                    .filter(Topic.course_id == course.id, Topic.code == t_code)
                    .first()
                )
                if topic is None:
                    topic = Topic(
                        course_id=course.id,
                        code=t_code,
                        title=t_title,
                        description=str(t_desc).strip() if t_desc is not None else None,
                        order_index=t_order,
                        is_optional=t_optional,
                    )
                    db.add(topic)
                    db.flush()
                    stats["topics_created"] += 1
                else:
                    topic.title = t_title
                    if t_desc is not None:
                        topic.description = str(t_desc).strip()
                    topic.order_index = t_order
                    if "is_optional" in t_item:
                        topic.is_optional = t_optional
                    db.flush()
                    stats["topics_updated"] += 1

                # Thu thập danh sách tiên quyết của chủ đề này để giải quyết sau khi đã tạo toàn bộ đỉnh
                if sync_prerequisites and "prerequisites" in t_item:
                    synced_topic_keys.add((c_code, t_code))
                prereq_refs = t_item.get("prerequisites", []) or []
                if not isinstance(prereq_refs, list):
                    raise CurriculumImportError(
                        f"Trường 'prerequisites' của chủ đề '{c_code}:{t_code}' phải là danh sách mã chủ đề."
                    )
                for ref in prereq_refs:
                    ref_clean = str(ref).strip().upper()
                    if ref_clean:
                        pending_edges.append((c_code, t_code, ref_clean))

                # Nhập danh sách bài giảng Lý thuyết (lessons)
                lessons_data = t_item.get("lessons", []) or []
                for l_idx, l_item in enumerate(lessons_data, start=1):
                    l_title = str(l_item.get("title") or "").strip()
                    l_content = l_item.get("content_md")
                    if not l_title or l_content is None:
                        raise CurriculumImportError(
                            f"Bài giảng thứ #{l_idx} thuộc chủ đề '{c_code}:{t_code}' thiếu 'title' hoặc 'content_md'."
                        )
                    l_order = int(l_item.get("order_index", l_idx))
                    l_minutes = max(1, int(l_item.get("estimated_minutes", 10)))

                    lesson = (
                        db.query(Lesson)
                        .filter(Lesson.topic_id == topic.id, Lesson.title == l_title)
                        .first()
                    )
                    if lesson is None:
                        lesson = Lesson(
                            topic_id=topic.id,
                            title=l_title,
                            content_md=str(l_content),
                            order_index=l_order,
                            estimated_minutes=l_minutes,
                        )
                        db.add(lesson)
                        stats["lessons_created"] += 1
                    else:
                        lesson.content_md = str(l_content)
                        lesson.order_index = l_order
                        lesson.estimated_minutes = l_minutes
                        stats["lessons_updated"] += 1

                # Nhập danh sách câu hỏi trắc nghiệm 4 dạng (questions)
                questions_data = t_item.get("questions", []) or []
                for q_idx, q_item in enumerate(questions_data, start=1):
                    q_type = str(q_item.get("question_type") or "concept_mcq").strip()
                    if q_type not in QUESTION_TYPES:
                        raise CurriculumImportError(
                            f"Câu hỏi #{q_idx} ({c_code}:{t_code}) có question_type='{q_type}' không hợp lệ."
                        )
                    q_skill = str(q_item.get("skill_dimension") or "theory").strip()
                    if q_skill not in SKILL_DIMENSIONS:
                        raise CurriculumImportError(
                            f"Câu hỏi #{q_idx} ({c_code}:{t_code}) có skill_dimension='{q_skill}' không hợp lệ."
                        )
                    q_err = str(q_item.get("primary_error_type") or "concept").strip()
                    if q_err not in ERROR_TYPES:
                        raise CurriculumImportError(
                            f"Câu hỏi #{q_idx} ({c_code}:{t_code}) có primary_error_type='{q_err}' không hợp lệ."
                        )
                    q_prompt = str(q_item.get("prompt_md") or "").strip()
                    q_ans = str(q_item.get("correct_answer") or "").strip()
                    if not q_prompt or not q_ans:
                        raise CurriculumImportError(
                            f"Câu hỏi #{q_idx} ({c_code}:{t_code}) thiếu 'prompt_md' hoặc 'correct_answer'."
                        )
                    q_weight = max(1, min(3, int(q_item.get("difficulty_weight", 1))))

                    existing_q = (
                        db.query(Question)
                        .filter(Question.topic_id == topic.id, Question.prompt_md == q_prompt)
                        .first()
                    )
                    if existing_q is None:
                        db.add(
                            Question(
                                topic_id=topic.id,
                                question_type=q_type,
                                skill_dimension=q_skill,
                                difficulty_weight=q_weight,
                                prompt_md=q_prompt,
                                code_snippet=q_item.get("code_snippet"),
                                options_json=q_item.get("options_json"),
                                correct_answer=q_ans,
                                explanation_md=q_item.get("explanation_md"),
                                primary_error_type=q_err,
                            )
                        )
                        stats["questions_created"] += 1
                    else:
                        existing_q.question_type = q_type
                        existing_q.skill_dimension = q_skill
                        existing_q.difficulty_weight = q_weight
                        existing_q.code_snippet = q_item.get("code_snippet")
                        existing_q.options_json = q_item.get("options_json")
                        existing_q.correct_answer = q_ans
                        existing_q.explanation_md = q_item.get("explanation_md")
                        existing_q.primary_error_type = q_err

                # Nhập bài tập gõ code & Test Cases (coding_exercises)
                exercises_data = t_item.get("coding_exercises", []) or []
                for ex_idx, ex_item in enumerate(exercises_data, start=1):
                    ex_title = str(ex_item.get("title") or "").strip()
                    ex_problem = ex_item.get("problem_md")
                    if not ex_title or not ex_problem:
                        raise CurriculumImportError(
                            f"Bài tập code #{ex_idx} ({c_code}:{t_code}) thiếu 'title' hoặc 'problem_md'."
                        )
                    ex_err = str(ex_item.get("primary_error_type") or "application").strip()
                    if ex_err not in ERROR_TYPES:
                        raise CurriculumImportError(
                            f"Bài tập code #{ex_idx} ({c_code}:{t_code}) có primary_error_type='{ex_err}' không hợp lệ."
                        )
                    ex_weight = max(1, min(3, int(ex_item.get("difficulty_weight", 2))))
                    ex_limit = max(1, int(ex_item.get("time_limit_sec", 3)))

                    exercise = (
                        db.query(CodingExercise)
                        .filter(CodingExercise.topic_id == topic.id, CodingExercise.title == ex_title)
                        .first()
                    )
                    if exercise is None:
                        exercise = CodingExercise(
                            topic_id=topic.id,
                            title=ex_title,
                            problem_md=str(ex_problem),
                            starter_code=ex_item.get("starter_code"),
                            solution_code=ex_item.get("solution_code"),
                            difficulty_weight=ex_weight,
                            hint_level_1=ex_item.get("hint_level_1"),
                            hint_level_2=ex_item.get("hint_level_2"),
                            primary_error_type=ex_err,
                            time_limit_sec=ex_limit,
                        )
                        db.add(exercise)
                        db.flush()
                        stats["exercises_created"] += 1
                    else:
                        exercise.problem_md = str(ex_problem)
                        exercise.starter_code = ex_item.get("starter_code")
                        exercise.solution_code = ex_item.get("solution_code")
                        exercise.difficulty_weight = ex_weight
                        exercise.hint_level_1 = ex_item.get("hint_level_1")
                        exercise.hint_level_2 = ex_item.get("hint_level_2")
                        exercise.primary_error_type = ex_err
                        exercise.time_limit_sec = ex_limit
                        db.query(CodingTestCase).filter(CodingTestCase.exercise_id == exercise.id).delete()
                        db.flush()

                    for tc_idx, tc_item in enumerate(ex_item.get("test_cases", []) or [], start=1):
                        db.add(
                            CodingTestCase(
                                exercise_id=exercise.id,
                                input_data=str(tc_item.get("input_data", "")),
                                expected_output=str(tc_item.get("expected_output", "")),
                                is_hidden=bool(tc_item.get("is_hidden", False)),
                                order_index=int(tc_item.get("order_index", tc_idx)),
                                description=str(tc_item.get("description", ""))[:255],
                            )
                        )
                        stats["test_cases_created"] += 1

        # Xử lý thêm cross_prerequisites ở mức top-level (nếu có)
        for cp in cross_prereqs_data:
            p_course = str(cp.get("prerequisite_course") or "").strip().upper()
            p_topic = str(cp.get("prerequisite_topic") or "").strip().upper()
            t_course = str(cp.get("course") or "").strip().upper()
            t_topic = str(cp.get("topic") or "").strip().upper()
            if not (p_course and p_topic and t_course and t_topic):
                raise CurriculumImportError("Mục 'cross_prerequisites' thiếu mã khóa học hoặc mã chủ đề.")
            pending_edges.append((t_course, t_topic, f"{p_course}:{p_topic}"))

        db.flush()

        # Lập bảng tra cứu toàn bộ chủ đề hiện có trong CSDL: (COURSE_CODE, TOPIC_CODE) -> Topic
        all_courses = {c.id: c.code for c in db.query(Course).all()}
        all_topics = db.query(Topic).all()
        topic_by_key: dict[tuple[str, str], Topic] = {
            (all_courses[t.course_id], t.code): t for t in all_topics if t.course_id in all_courses
        }
        label_lookup: dict[int, str] = {
            t.id: f"{all_courses.get(t.course_id, '?')}:{t.code}" for t in all_topics
        }

        existing_edge_pairs: set[tuple[int, int]] = {
            (row.prerequisite_topic_id, row.topic_id)
            for row in db.query(TopicPrerequisite).all()
        }
        desired_edges_by_target: dict[int, set[int]] = {}
        new_edge_pairs: list[tuple[int, int]] = []

        for target_c_code, target_t_code, prereq_ref in pending_edges:
            target_topic = topic_by_key.get((target_c_code, target_t_code))
            if target_topic is None:
                raise CurriculumImportError(f"Không tìm thấy chủ đề đích '{target_c_code}:{target_t_code}'.")

            if ":" in prereq_ref:
                prereq_c_code, prereq_t_code = [part.strip() for part in prereq_ref.split(":", 1)]
            else:
                prereq_c_code, prereq_t_code = target_c_code, prereq_ref

            prereq_topic = topic_by_key.get((prereq_c_code, prereq_t_code))
            if prereq_topic is None:
                raise CurriculumImportError(
                    f"Không tìm thấy chủ đề tiên quyết '{prereq_c_code}:{prereq_t_code}' "
                    f"(được khai báo tại '{target_c_code}:{target_t_code}')."
                )

            desired_edges_by_target.setdefault(target_topic.id, set()).add(prereq_topic.id)
            pair = (prereq_topic.id, target_topic.id)
            if pair not in existing_edge_pairs and pair not in new_edge_pairs:
                new_edge_pairs.append(pair)
            elif prereq_topic.id == target_topic.id:
                new_edge_pairs.append(pair)

        # Nếu bật sync_prerequisites, lọc bỏ các cạnh tiên quyết cũ không còn nằm trong payload mới
        removed_edge_pairs: set[tuple[int, int]] = set()
        if sync_prerequisites and synced_topic_keys:
            synced_topic_ids = {
                topic_by_key[k].id for k in synced_topic_keys if k in topic_by_key
            }
            for prereq_id, target_id in existing_edge_pairs:
                if target_id in synced_topic_ids and prereq_id not in desired_edges_by_target.get(target_id, set()):
                    removed_edge_pairs.add((prereq_id, target_id))

        # Kiểm tra tính không chu trình (DAG) trên toàn bộ đồ thị hợp nhất trước khi lưu cạnh
        combined_edges = [e for e in existing_edge_pairs if e not in removed_edge_pairs] + new_edge_pairs
        is_valid, _, err_msg = validate_dag(
            nodes=[t.id for t in all_topics],
            edges=combined_edges,
            label_lookup=label_lookup,
        )
        if not is_valid:
            raise CurriculumImportError(err_msg or "Đồ thị chủ đề tiên quyết chứa chu trình không hợp lệ.")

        if removed_edge_pairs:
            for prereq_id, target_id in removed_edge_pairs:
                (
                    db.query(TopicPrerequisite)
                    .filter(
                        TopicPrerequisite.prerequisite_topic_id == prereq_id,
                        TopicPrerequisite.topic_id == target_id,
                    )
                    .delete()
                )

        for prereq_id, target_id in new_edge_pairs:
            db.add(
                TopicPrerequisite(
                    prerequisite_topic_id=prereq_id,
                    topic_id=target_id,
                )
            )
            stats["prerequisites_created"] += 1

        db.commit()
        return stats

    except Exception:
        db.rollback()
        raise


def load_curriculum_file(
    db: Session,
    json_path: Union[str, Path],
    instructor_id: int,
    allow_overwrite_others: bool = False,
    sync_prerequisites: bool = False,
) -> dict[str, int]:
    """Đọc file JSON trên đĩa (UTF-8) và import vào CSDL."""
    path = Path(json_path)
    content = path.read_text(encoding="utf-8")
    return import_curriculum_json(
        db,
        content,
        instructor_id=instructor_id,
        allow_overwrite_others=allow_overwrite_others,
        sync_prerequisites=sync_prerequisites,
    )


def export_course_to_dict(db: Session, course_id: int) -> dict[str, Any]:
    """Xuất toàn bộ cấu trúc Khóa học (Topics, DAG, Lessons, Questions, Coding Exercises) ra dict JSON."""
    course = db.get(Course, course_id)
    if course is None:
        raise ValueError(f"Không tìm thấy khóa học id={course_id}")

    all_courses = {c.id: c.code for c in db.query(Course).all()}
    all_topics_map = {t.id: t for t in db.query(Topic).all()}

    topics = (
        db.query(Topic)
        .filter(Topic.course_id == course.id)
        .order_by(Topic.order_index.asc(), Topic.id.asc())
        .all()
    )
    topic_ids = [t.id for t in topics]

    prereqs_by_topic: dict[int, list[str]] = {tid: [] for tid in topic_ids}
    if topic_ids:
        prereq_rows = (
            db.query(TopicPrerequisite)
            .filter(TopicPrerequisite.topic_id.in_(topic_ids))
            .all()
        )
        for row in prereq_rows:
            p_topic = all_topics_map.get(row.prerequisite_topic_id)
            if p_topic is not None:
                if p_topic.course_id == course.id:
                    prereqs_by_topic[row.topic_id].append(p_topic.code)
                else:
                    ext_course_code = all_courses.get(p_topic.course_id, "")
                    prereqs_by_topic[row.topic_id].append(f"{ext_course_code}:{p_topic.code}")

    exported_topics: list[dict[str, Any]] = []
    for t in topics:
        lessons = (
            db.query(Lesson)
            .filter(Lesson.topic_id == t.id)
            .order_by(Lesson.order_index.asc(), Lesson.id.asc())
            .all()
        )
        questions = (
            db.query(Question)
            .filter(Question.topic_id == t.id)
            .order_by(Question.id.asc())
            .all()
        )
        exercises = (
            db.query(CodingExercise)
            .filter(CodingExercise.topic_id == t.id)
            .order_by(CodingExercise.id.asc())
            .all()
        )

        exported_topics.append(
            {
                "code": t.code,
                "title": t.title,
                "description": t.description or "",
                "order_index": t.order_index,
                "is_optional": bool(t.is_optional),
                "prerequisites": sorted(prereqs_by_topic.get(t.id, [])),
                "lessons": [
                    {
                        "title": l.title,
                        "order_index": l.order_index,
                        "estimated_minutes": l.estimated_minutes,
                        "content_md": l.content_md,
                    }
                    for l in lessons
                ],
                "questions": [
                    {
                        "question_type": q.question_type,
                        "skill_dimension": q.skill_dimension,
                        "difficulty_weight": q.difficulty_weight,
                        "prompt_md": q.prompt_md,
                        "code_snippet": q.code_snippet,
                        "options_json": q.options_json,
                        "correct_answer": q.correct_answer,
                        "explanation_md": q.explanation_md,
                        "primary_error_type": q.primary_error_type,
                    }
                    for q in questions
                ],
                "coding_exercises": [
                    {
                        "title": ex.title,
                        "problem_md": ex.problem_md,
                        "starter_code": ex.starter_code,
                        "solution_code": ex.solution_code,
                        "difficulty_weight": ex.difficulty_weight,
                        "hint_level_1": ex.hint_level_1,
                        "hint_level_2": ex.hint_level_2,
                        "primary_error_type": ex.primary_error_type,
                        "time_limit_sec": ex.time_limit_sec,
                        "test_cases": [
                            {
                                "input_data": tc.input_data,
                                "expected_output": tc.expected_output,
                                "is_hidden": tc.is_hidden,
                                "order_index": tc.order_index,
                                "description": tc.description,
                            }
                            for tc in sorted(ex.test_cases, key=lambda x: (x.order_index, x.id))
                        ],
                    }
                    for ex in exercises
                ],
            }
        )

    return {
        "code": course.code,
        "title": course.title,
        "description": course.description or "",
        "is_published": course.is_published,
        "topics": exported_topics,
    }
