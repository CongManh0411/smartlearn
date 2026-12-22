from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.mysql import MEDIUMTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    """Return naive UTC datetime compatible with MySQL DATETIME columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


MYSQL_TABLE_OPTS = {
    "mysql_engine": "InnoDB",
    "mysql_charset": "utf8mb4",
    "mysql_collate": "utf8mb4_unicode_ci",
}

MEDIUM_TEXT_COL = Text().with_variant(MEDIUMTEXT(), "mysql")

USER_ROLES = ("admin", "instructor", "student")
QUESTION_TYPES = ("concept_mcq", "code_tracing", "find_bug", "fill_in_code")
SKILL_DIMENSIONS = ("theory", "code")
ERROR_TYPES = ("concept", "syntax", "logic", "code_tracing", "application")
ATTEMPT_MODES = (
    "diagnostic",
    "topic_quiz",
    "reassessment",
    "smart_practice",
    "mini_check",
    "coding_lab",
)
ITEM_TYPES = ("question", "coding_exercise")
MASTERY_STATUSES = ("not_started", "weak", "in_progress", "mastered")
GAP_TYPES = ("none", "root_gap", "local_gap", "skill_imbalance")


# 1. users
class User(Base):
    __tablename__ = "users"
    __table_args__ = (MYSQL_TABLE_OPTS,)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(
        Enum(*USER_ROLES, name="user_role_enum"),
        nullable=False,
        default="student",
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    taught_courses: Mapped[list["Course"]] = relationship("Course", back_populates="instructor")
    enrollments: Mapped[list["CourseEnrollment"]] = relationship("CourseEnrollment", back_populates="student")


# 2. system_settings
class SystemSetting(Base):
    __tablename__ = "system_settings"
    __table_args__ = (MYSQL_TABLE_OPTS,)

    setting_key: Mapped[str] = mapped_column(String(64), primary_key=True)
    setting_value: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(String(255), nullable=False, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)


# 3. courses
class Course(Base):
    __tablename__ = "courses"
    __table_args__ = (MYSQL_TABLE_OPTS,)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    instructor_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    instructor: Mapped["User"] = relationship("User", back_populates="taught_courses")
    topics: Mapped[list["Topic"]] = relationship("Topic", back_populates="course", cascade="all, delete-orphan")
    enrollments: Mapped[list["CourseEnrollment"]] = relationship(
        "CourseEnrollment", back_populates="course", cascade="all, delete-orphan"
    )


# 4. course_enrollments
class CourseEnrollment(Base):
    __tablename__ = "course_enrollments"
    __table_args__ = (
        UniqueConstraint("student_id", "course_id", name="uq_enrollment_student_course"),
        MYSQL_TABLE_OPTS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    diagnostic_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    enrolled_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)

    student: Mapped["User"] = relationship("User", back_populates="enrollments")
    course: Mapped["Course"] = relationship("Course", back_populates="enrollments")


# 5. topics
class Topic(Base):
    __tablename__ = "topics"
    __table_args__ = (
        UniqueConstraint("course_id", "code", name="uq_topics_course_code"),
        MYSQL_TABLE_OPTS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_optional: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)

    course: Mapped["Course"] = relationship("Course", back_populates="topics")
    lessons: Mapped[list["Lesson"]] = relationship("Lesson", back_populates="topic", cascade="all, delete-orphan")
    questions: Mapped[list["Question"]] = relationship("Question", back_populates="topic", cascade="all, delete-orphan")
    coding_exercises: Mapped[list["CodingExercise"]] = relationship(
        "CodingExercise", back_populates="topic", cascade="all, delete-orphan"
    )


# 6. topic_prerequisites
class TopicPrerequisite(Base):
    __tablename__ = "topic_prerequisites"
    __table_args__ = (
        UniqueConstraint("topic_id", "prerequisite_topic_id", name="uq_topic_prereq"),
        MYSQL_TABLE_OPTS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    prerequisite_topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)


# 7. lessons
class Lesson(Base):
    __tablename__ = "lessons"
    __table_args__ = (MYSQL_TABLE_OPTS,)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content_md: Mapped[str] = mapped_column(MEDIUM_TEXT_COL, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)

    topic: Mapped["Topic"] = relationship("Topic", back_populates="lessons")


# 8. student_lesson_progress
class StudentLessonProgress(Base):
    __tablename__ = "student_lesson_progress"
    __table_args__ = (
        UniqueConstraint("student_id", "lesson_id", name="uq_student_lesson"),
        MYSQL_TABLE_OPTS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    lesson_id: Mapped[int] = mapped_column(ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)


# 9. questions
class Question(Base):
    __tablename__ = "questions"
    __table_args__ = (
        Index("idx_questions_topic_skill", "topic_id", "skill_dimension"),
        MYSQL_TABLE_OPTS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    question_type: Mapped[str] = mapped_column(
        Enum(*QUESTION_TYPES, name="question_type_enum"),
        nullable=False,
    )
    skill_dimension: Mapped[str] = mapped_column(
        Enum(*SKILL_DIMENSIONS, name="skill_dimension_enum"),
        nullable=False,
        default="theory",
    )
    difficulty_weight: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    prompt_md: Mapped[str] = mapped_column(Text, nullable=False)
    code_snippet: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    options_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    correct_answer: Mapped[str] = mapped_column(String(255), nullable=False)
    explanation_md: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    primary_error_type: Mapped[str] = mapped_column(
        Enum(*ERROR_TYPES, name="question_error_type_enum"),
        nullable=False,
        default="concept",
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)

    topic: Mapped["Topic"] = relationship("Topic", back_populates="questions")


# 10. coding_exercises
class CodingExercise(Base):
    __tablename__ = "coding_exercises"
    __table_args__ = (MYSQL_TABLE_OPTS,)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    problem_md: Mapped[str] = mapped_column(MEDIUM_TEXT_COL, nullable=False)
    starter_code: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    solution_code: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    difficulty_weight: Mapped[int] = mapped_column(Integer, nullable=False, default=2)
    hint_level_1: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    hint_level_2: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    primary_error_type: Mapped[str] = mapped_column(
        Enum(*ERROR_TYPES, name="exercise_error_type_enum"),
        nullable=False,
        default="application",
    )
    time_limit_sec: Mapped[int] = mapped_column(Integer, nullable=False, default=3)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)

    topic: Mapped["Topic"] = relationship("Topic", back_populates="coding_exercises")
    test_cases: Mapped[list["CodingTestCase"]] = relationship(
        "CodingTestCase", back_populates="exercise", cascade="all, delete-orphan"
    )


# 11. coding_test_cases
class CodingTestCase(Base):
    __tablename__ = "coding_test_cases"
    __table_args__ = (MYSQL_TABLE_OPTS,)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exercise_id: Mapped[int] = mapped_column(ForeignKey("coding_exercises.id", ondelete="CASCADE"), nullable=False)
    input_data: Mapped[str] = mapped_column(Text, nullable=False)
    expected_output: Mapped[str] = mapped_column(Text, nullable=False)
    is_hidden: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    description: Mapped[str] = mapped_column(String(255), nullable=False, default="")

    exercise: Mapped["CodingExercise"] = relationship("CodingExercise", back_populates="test_cases")


# 12. assessment_attempts
class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"
    __table_args__ = (
        Index("idx_attempts_student_mode", "student_id", "mode"),
        MYSQL_TABLE_OPTS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    topic_id: Mapped[Optional[int]] = mapped_column(ForeignKey("topics.id", ondelete="SET NULL"), nullable=True)
    mode: Mapped[str] = mapped_column(Enum(*ATTEMPT_MODES, name="attempt_mode_enum"), nullable=False)
    total_items: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    correct_items: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    score_percent: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


# 13. student_item_states
class StudentItemState(Base):
    __tablename__ = "student_item_states"
    __table_args__ = (
        UniqueConstraint("student_id", "question_id", name="uq_student_question"),
        UniqueConstraint("student_id", "exercise_id", name="uq_student_exercise"),
        Index("idx_item_states_review", "student_id", "next_review_at"),
        MYSQL_TABLE_OPTS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    item_type: Mapped[str] = mapped_column(Enum(*ITEM_TYPES, name="item_type_enum"), nullable=False)
    question_id: Mapped[Optional[int]] = mapped_column(ForeignKey("questions.id", ondelete="CASCADE"), nullable=True)
    exercise_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("coding_exercises.id", ondelete="CASCADE"), nullable=True
    )
    last_is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    fail_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    attempt_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    best_pass_rate: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    effective_evidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    last_error_type: Mapped[Optional[str]] = mapped_column(
        Enum(*ERROR_TYPES, name="item_last_error_enum"), nullable=True
    )
    last_submitted_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    leitner_box: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    next_review_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow, onupdate=utcnow)


# 14. mastery_snapshots
class MasterySnapshot(Base):
    __tablename__ = "mastery_snapshots"
    __table_args__ = (
        Index("idx_snapshots_student_topic_time", "student_id", "topic_id", "recorded_at"),
        MYSQL_TABLE_OPTS,
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), nullable=False)
    attempt_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("assessment_attempts.id", ondelete="SET NULL"), nullable=True
    )
    progress_p: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    theory_m: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    code_m: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    confidence_c: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    raw_m: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    effective_m: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    mastery_status: Mapped[str] = mapped_column(
        Enum(*MASTERY_STATUSES, name="mastery_status_enum"),
        nullable=False,
        default="not_started",
    )
    gap_type: Mapped[str] = mapped_column(
        Enum(*GAP_TYPES, name="gap_type_enum"),
        nullable=False,
        default="none",
    )
    dominant_error_type: Mapped[Optional[str]] = mapped_column(
        Enum(*ERROR_TYPES, name="snapshot_error_enum"),
        nullable=True,
    )
    recorded_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)
