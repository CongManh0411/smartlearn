"""
Khởi tạo CSDL MySQL 8.x cho SmartLearn:
1. Tự động tạo database `smartlearn` (utf8mb4_unicode_ci) nếu chưa tồn tại.
2. Tạo toàn bộ 14 bảng theo SQLAlchemy ORM (đồng bộ 1-1 với database/schema.sql).
3. Khởi tạo 8 tham số ngưỡng hệ thống (system_settings), 3 tài khoản mẫu (admin, instructor, student)
   và nạp DUY NHẤT bộ giáo án chính Lộ trình Python -> AI (PY-G1 .. PY-G6), không nạp trùng bộ mẫu cũ.
"""

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pymysql
from sqlalchemy import inspect

from app.config import (
    MYSQL_DATABASE,
    MYSQL_HOST,
    MYSQL_PORT,
    MYSQL_USER,
)
from app.database import (
    Base,
    SessionLocal,
    engine,
    ensure_mysql_database_exists,
    ensure_schema_columns,
)
from app.models import (
    CodingExercise,
    CodingTestCase,
    Course,
    Lesson,
    Question,
    SystemSetting,
    Topic,
    TopicPrerequisite,
    User,
)
from app.seed import seed_initial_data
from app.services.json_importer import load_curriculum_file

ROADMAP_CURRICULUM_PATH = ROOT_DIR / "database" / "python_ai_roadmap_curriculum.json"


def main() -> int:
    parser = argparse.ArgumentParser(description="Khởi tạo CSDL MySQL và nạp bộ giáo án chính SmartLearn.")
    parser.add_argument(
        "--clean-legacy-sample",
        action="store_true",
        help="Xóa 2 khóa học mẫu cũ (PY-BASIC, PY-OOP) nếu đang tồn tại trong CSDL để tránh trùng lặp.",
    )
    args = parser.parse_args()

    print(f"[SmartLearn] Đang kết nối tới MySQL tại {MYSQL_USER}@{MYSQL_HOST}:{MYSQL_PORT} ...")
    try:
        ensure_mysql_database_exists()
    except pymysql.err.OperationalError as exc:
        code = exc.args[0] if exc.args else None
        print(f"\n[LỖI KẾT NỐI MYSQL] ({code}) {exc}")
        if code == 1045:
            print(
                "-> Sai tài khoản hoặc mật khẩu MySQL.\n"
                "   Hãy mở file `.env` và điền đúng `MYSQL_USER` và `MYSQL_PASSWORD`, sau đó chạy lại lệnh này."
            )
        elif code == 2003:
            print(
                "-> Không kết nối được tới MySQL Server.\n"
                "   Hãy kiểm tra dịch vụ MySQL80 đã bật chưa và cổng `MYSQL_PORT` trong `.env` (mặc định 3306)."
            )
        return 1

    print(f"[SmartLearn] Đã đảm bảo database `{MYSQL_DATABASE}` (utf8mb4_unicode_ci) tồn tại.")
    Base.metadata.create_all(bind=engine)
    ensure_schema_columns(engine)

    db = SessionLocal()
    try:
        # Chỉ seed settings + users; không nạp bộ mẫu cũ sample_curriculum.json để tránh trùng nội dung
        seed_initial_data(db, seed_curriculum=False)
        if args.clean_legacy_sample:
            legacy_courses = db.query(Course).filter(Course.code.in_(("PY-BASIC", "PY-OOP"))).all()
            for lc in legacy_courses:
                db.delete(lc)
            if legacy_courses:
                db.commit()
                print(
                    f"[SmartLearn] Đã dọn {len(legacy_courses)} khóa mẫu cũ "
                    f"({', '.join(c.code for c in legacy_courses)})."
                )
        if ROADMAP_CURRICULUM_PATH.exists():
            instructor = db.query(User).filter(User.role == "instructor").order_by(User.id.asc()).first()
            if instructor is None:
                instructor = db.query(User).order_by(User.id.asc()).first()
            if instructor is not None:
                load_curriculum_file(
                    db,
                    ROADMAP_CURRICULUM_PATH,
                    instructor_id=instructor.id,
                    sync_prerequisites=True,
                )
        else:
            print(
                f"[CẢNH BÁO] Không tìm thấy {ROADMAP_CURRICULUM_PATH}. "
                "Hãy chạy scripts/import_python_ai_roadmap.py trước."
            )
        legacy_still = db.query(Course).filter(Course.code.in_(("PY-BASIC", "PY-OOP"))).count()
        if legacy_still > 0:
            print(
                "[Lưu ý] Phát hiện khóa mẫu cũ (PY-BASIC/PY-OOP) từ lần khởi tạo trước. "
                "Chạy thêm `--clean-legacy-sample` nếu muốn gỡ bỏ hoàn toàn."
            )
        user_count = db.query(User).count()
        setting_count = db.query(SystemSetting).count()
        course_count = db.query(Course).count()
        topic_count = db.query(Topic).count()
        edge_count = db.query(TopicPrerequisite).count()
        lesson_count = db.query(Lesson).count()
        question_count = db.query(Question).count()
        exercise_count = db.query(CodingExercise).count()
        tc_count = db.query(CodingTestCase).count()
    finally:
        db.close()

    tables = sorted(inspect(engine).get_table_names())
    print(f"[SmartLearn] Đã khởi tạo thành công {len(tables)} bảng trên MySQL:")
    for idx, tbl in enumerate(tables, start=1):
        print(f"  {idx:02d}. {tbl}")
    print(
        f"[SmartLearn] Seed dữ liệu: {setting_count} system_settings, {user_count} users, "
        f"{course_count} courses, {topic_count} topics ({edge_count} cạnh DAG), {lesson_count} lessons, "
        f"{question_count} questions (4 dạng), {exercise_count} coding_exercises ({tc_count} test_cases)."
    )
    print("[SmartLearn] Hoàn tất! Bạn có thể chạy server bằng: .venv\\Scripts\\uvicorn.exe app.main:app --reload")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
