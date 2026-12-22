from typing import Optional

from pydantic import BaseModel, Field


class CourseUpsertRequest(BaseModel):
    code: str
    title: str
    description: Optional[str] = None
    is_published: bool = False


class TopicCreateRequest(BaseModel):
    code: str
    title: str
    description: Optional[str] = None
    order_index: int = 1
    prerequisite_ids: list[int] = Field(default_factory=list)


class TopicUpdateRequest(BaseModel):
    code: str
    title: str
    description: Optional[str] = None
    order_index: int = 1


class PrerequisiteEdgeCreateRequest(BaseModel):
    prerequisite_topic_id: int
    topic_id: int


class LessonUpsertRequest(BaseModel):
    title: str
    content_md: str
    order_index: int = 1
    estimated_minutes: int = 10


class QuestionOptionInput(BaseModel):
    key: str
    text: str = ""
    distractor_error_type: Optional[str] = None


class QuestionUpsertRequest(BaseModel):
    question_type: str = "concept_mcq"
    skill_dimension: str = "theory"
    difficulty_weight: int = 1
    primary_error_type: str = "concept"
    prompt_md: str
    code_snippet: Optional[str] = None
    options: list[QuestionOptionInput] = Field(default_factory=list)
    correct_answer: str
    explanation_md: Optional[str] = None


class CodingTestCaseInput(BaseModel):
    input_data: str = ""
    expected_output: str = ""
    description: str = ""
    is_hidden: bool = False


class CodingExerciseUpsertRequest(BaseModel):
    title: str
    problem_md: str
    starter_code: str = ""
    solution_code: Optional[str] = None
    difficulty_weight: int = 2
    primary_error_type: str = "application"
    time_limit_sec: int = 3
    hint_level_1: Optional[str] = None
    hint_level_2: Optional[str] = None
    test_cases: list[CodingTestCaseInput] = Field(default_factory=list)


class CurriculumJsonTextImportRequest(BaseModel):
    json_text: str
