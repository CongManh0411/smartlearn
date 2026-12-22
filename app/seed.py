from pathlib import Path

from sqlalchemy.orm import Session

from app.models import Course, Question, SystemSetting, User
from app.security import hash_password
from app.services.json_importer import load_curriculum_file

SAMPLE_CURRICULUM_PATH = Path(__file__).resolve().parent.parent / "database" / "sample_curriculum.json"
ROADMAP_CURRICULUM_PATH = Path(__file__).resolve().parent.parent / "database" / "python_ai_roadmap_curriculum.json"

DEFAULT_SETTINGS = [
    ("theory_weight", "0.40", "Trọng số năng lực Trắc nghiệm Lý thuyết M_th trong M_raw"),
    ("code_weight", "0.60", "Trọng số năng lực Thực hành Gõ Code M_code trong M_raw"),
    ("mastery_threshold", "75.0", "Ngưỡng điểm thành thạo hiệu lực M(t) để công nhận Mastered"),
    ("theory_floor", "60.0", "Sàn tối thiểu năng lực Lý thuyết M_th để công nhận Mastered"),
    ("code_floor", "65.0", "Sàn tối thiểu năng lực Thực hành Code M_code để công nhận Mastered"),
    ("confidence_threshold", "0.75", "Ngưỡng độ tin cậy tối thiểu C(t) để công nhận Mastered"),
    ("min_theory_questions", "3", "Số câu hỏi lý thuyết độc nhất tối thiểu N_min,th đạt độ tin cậy tối đa"),
    ("min_code_exercises", "5", "Số câu/bài thực hành code độc nhất tối thiểu N_min,code đạt độ tin cậy tối đa"),
]

DEFAULT_USERS = [
    ("admin", "admin@smartlearn.edu.vn", "Quản trị viên Hệ thống", "admin123", "admin"),
    ("instructor", "instructor@smartlearn.edu.vn", "TS. Nguyễn Văn Giảng", "instructor123", "instructor"),
    ("student", "student@smartlearn.edu.vn", "Trần Minh Sinh Viên", "student123", "student"),
]


def seed_initial_data(
    db: Session,
    seed_curriculum: bool = True,
    curriculum_mode: str = "sample",
    include_demo_users: bool = True,
) -> None:
    for key, value, desc in DEFAULT_SETTINGS:
        if not db.get(SystemSetting, key):
            db.add(SystemSetting(setting_key=key, setting_value=value, description=desc))

    if include_demo_users:
        for username, email, full_name, raw_pw, role in DEFAULT_USERS:
            exists = db.query(User).filter(User.username == username).first()
            if not exists:
                db.add(
                    User(
                        username=username,
                        email=email,
                        full_name=full_name,
                        password_hash=hash_password(raw_pw),
                        role=role,
                        is_active=True,
                    )
                )
    db.commit()

    if not seed_curriculum:
        return

    target_path = (
        ROADMAP_CURRICULUM_PATH
        if curriculum_mode == "roadmap" and ROADMAP_CURRICULUM_PATH.exists()
        else SAMPLE_CURRICULUM_PATH
    )
    if target_path.exists():
        if db.query(Course).count() == 0 or db.query(Question).count() <= 1:
            instructor = db.query(User).filter(User.role == "instructor").order_by(User.id.asc()).first()
            if instructor is None:
                instructor = db.query(User).order_by(User.id.asc()).first()
            if instructor is not None:
                load_curriculum_file(
                    db,
                    target_path,
                    instructor_id=instructor.id,
                    allow_overwrite_others=True,
                )
