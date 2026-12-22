from typing import Any, Optional

from pydantic import BaseModel


class LessonProgressRequest(BaseModel):
    completed: bool = True


class EnrollCourseResponse(BaseModel):
    message: str
    course_id: int
    enrolled: bool


class LessonProgressResponse(BaseModel):
    message: str
    course_id: int
    lesson_id: int
    is_completed: bool
    topic_progress: dict[str, Any]
    course_progress: dict[str, Any]
    next_lesson_id: Optional[int] = None
