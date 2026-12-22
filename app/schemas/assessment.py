from typing import Optional

from pydantic import BaseModel, Field


class QuizSubmissionRequest(BaseModel):
    answers: dict[str, str] = Field(default_factory=dict)
    selected_question_ids: Optional[list[int]] = None
    target_error_type: Optional[str] = None
    course_id: Optional[int] = None
