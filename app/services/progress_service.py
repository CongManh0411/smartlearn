"""
Dịch vụ tính toán và lưu trữ Tiến độ học tập bài giảng P(t).

Theo Mục 7.1 Đề xuất đề tài SmartLearn:
    P(t) = (L_done(t) / L_total(t)) * 100
Tiến độ đọc bài P(t) được quản lý hoàn toàn độc lập với điểm năng lực M_th(t), M_code(t) và M(t):
việc đọc xong 100% bài giảng KHÔNG làm tăng điểm thành thạo hay độ tin cậy C(t).
"""

from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.models import (
    CourseEnrollment,
    Lesson,
    StudentLessonProgress,
    Topic,
    utcnow,
)


def calculate_progress_percent(done_count: int, total_count: int) -> float:
    """Tính P(t) = (L_done / L_total) * 100, làm tròn 2 chữ số thập phân."""
    if total_count <= 0 or done_count <= 0:
        return 0.0
    ratio = min(1.0, max(0.0, done_count / total_count))
    return round(ratio * 100.0, 2)


def ensure_student_enrollment(db: Session, student_id: int, course_id: int) -> CourseEnrollment:
    """Đảm bảo sinh viên đã được ghi danh vào khóa học (idempotent)."""
    enrollment = (
        db.query(CourseEnrollment)
        .filter(
            CourseEnrollment.student_id == student_id,
            CourseEnrollment.course_id == course_id,
        )
        .first()
    )
    if not enrollment:
        enrollment = CourseEnrollment(
            student_id=student_id,
            course_id=course_id,
            diagnostic_completed=False,
        )
        db.add(enrollment)
        db.commit()
        db.refresh(enrollment)
    return enrollment


def set_lesson_completion(
    db: Session,
    student_id: int,
    lesson_id: int,
    is_completed: bool = True,
) -> StudentLessonProgress:
    """Ghi nhận hoặc cập nhật trạng thái hoàn thành một bài giảng lý thuyết của sinh viên."""
    record = (
        db.query(StudentLessonProgress)
        .filter(
            StudentLessonProgress.student_id == student_id,
            StudentLessonProgress.lesson_id == lesson_id,
        )
        .first()
    )
    if record is None:
        record = StudentLessonProgress(
            student_id=student_id,
            lesson_id=lesson_id,
            is_completed=is_completed,
            completed_at=utcnow(),
        )
        db.add(record)
    else:
        record.is_completed = is_completed
        if is_completed:
            record.completed_at = utcnow()

    db.commit()
    db.refresh(record)
    return record


def get_topic_progress(db: Session, student_id: int, topic_id: int) -> dict[str, Any]:
    """Tính tiến độ P(t) của một sinh viên trên một chủ đề cụ thể."""
    lesson_ids = [
        row[0]
        for row in db.query(Lesson.id).filter(Lesson.topic_id == topic_id).all()
    ]
    total_count = len(lesson_ids)
    if total_count == 0:
        return {
            "topic_id": topic_id,
            "done_count": 0,
            "total_count": 0,
            "progress_p": 0.0,
            "completed_lesson_ids": set(),
        }

    completed_ids = {
        row[0]
        for row in db.query(StudentLessonProgress.lesson_id)
        .filter(
            StudentLessonProgress.student_id == student_id,
            StudentLessonProgress.lesson_id.in_(lesson_ids),
            StudentLessonProgress.is_completed.is_(True),
        )
        .all()
    }
    done_count = len(completed_ids)
    return {
        "topic_id": topic_id,
        "done_count": done_count,
        "total_count": total_count,
        "progress_p": calculate_progress_percent(done_count, total_count),
        "completed_lesson_ids": completed_ids,
    }


def get_course_progress(db: Session, student_id: int, course_id: int) -> dict[str, Any]:
    """
    Tổng hợp tiến độ P(t) cho toàn bộ các chủ đề trong một khóa học chỉ với các truy vấn gộp (không N+1).
    """
    topics = db.query(Topic).filter(Topic.course_id == course_id).all()
    topic_ids = [t.id for t in topics]
    if not topic_ids:
        return {
            "course_id": course_id,
            "course_done_lessons": 0,
            "course_total_lessons": 0,
            "course_progress_p": 0.0,
            "completed_lesson_ids": set(),
            "topics": {},
        }

    lessons = db.query(Lesson.id, Lesson.topic_id).filter(Lesson.topic_id.in_(topic_ids)).all()
    all_lesson_ids = [lid for lid, _ in lessons]

    completed_ids: set[int] = set()
    if all_lesson_ids and student_id:
        completed_ids = {
            row[0]
            for row in db.query(StudentLessonProgress.lesson_id)
            .filter(
                StudentLessonProgress.student_id == student_id,
                StudentLessonProgress.lesson_id.in_(all_lesson_ids),
                StudentLessonProgress.is_completed.is_(True),
            )
            .all()
        }

    lessons_by_topic: dict[int, list[int]] = {tid: [] for tid in topic_ids}
    for lid, tid in lessons:
        lessons_by_topic[tid].append(lid)

    topic_map: dict[int, dict[str, Any]] = {}
    for tid in topic_ids:
        t_lessons = lessons_by_topic[tid]
        t_total = len(t_lessons)
        t_done = sum(1 for lid in t_lessons if lid in completed_ids)
        topic_map[tid] = {
            "topic_id": tid,
            "done_count": t_done,
            "total_count": t_total,
            "progress_p": calculate_progress_percent(t_done, t_total),
        }

    course_total = len(all_lesson_ids)
    course_done = len(completed_ids)
    return {
        "course_id": course_id,
        "course_done_lessons": course_done,
        "course_total_lessons": course_total,
        "course_progress_p": calculate_progress_percent(course_done, course_total),
        "completed_lesson_ids": completed_ids,
        "topics": topic_map,
    }
