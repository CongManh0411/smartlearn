"""
Công cụ CLI tạo tài khoản Quản trị viên (Admin) an toàn cho môi trường Production
và nạp tùy chọn bộ giáo án 6 lớp PY-G1..PY-G6 mà KHÔNG tạo tài khoản demo mật khẩu yếu.

Ví dụ chạy:
    python scripts/create_admin.py --username admin_prod --email admin@domain.vn --full-name "Quản trị viên" --seed-roadmap
"""

from __future__ import annotations

import argparse
import getpass
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.config import MIN_PASSWORD_LENGTH
from app.database import Base, SessionLocal, engine, ensure_mysql_database_exists
from app.models import User
from app.security import hash_password
from app.seed import ROADMAP_CURRICULUM_PATH, seed_initial_data
from app.services.json_importer import load_curriculum_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Khởi tạo tài khoản Admin Production cho SmartLearn")
    parser.add_argument("--username", required=True, help="Tên đăng nhập Admin")
    parser.add_argument("--email", required=True, help="Email Admin")
    parser.add_argument("--full-name", default="Quản trị viên SmartLearn", help="Họ tên hiển thị")
    parser.add_argument(
        "--password",
        default=os.getenv("ADMIN_PASSWORD", ""),
        help="Mật khẩu Admin (bỏ trống sẽ hỏi tương tác an toàn; hoặc đọc từ biến môi trường ADMIN_PASSWORD)",
    )
    parser.add_argument(
        "--seed-roadmap",
        action="store_true",
        help="Nạp sẵn tham số ngưỡng mặc định và bộ giáo án 6 lớp PY-G1..PY-G6",
    )
    args = parser.parse_args()

    username = args.username.strip().lower()
    email = args.email.strip().lower()
    password = args.password
    if not password:
        password = getpass.getpass("Nhập mật khẩu Admin (tối thiểu 8 ký tự): ")
        confirm = getpass.getpass("Nhập lại mật khẩu Admin: ")
        if password != confirm:
            print("LỖI: Mật khẩu xác nhận không khớp.", file=sys.stderr)
            return 1

    if len(password) < max(8, MIN_PASSWORD_LENGTH):
        print(
            f"LỖI: Mật khẩu Admin phải có ít nhất {max(8, MIN_PASSWORD_LENGTH)} ký tự.",
            file=sys.stderr,
        )
        return 1

    if password.lower() in {"admin123", "12345678", "password", "smartlearn"}:
        print("LỖI: Mật khẩu quá yếu, vui lòng chọn mật khẩu mạnh hơn.", file=sys.stderr)
        return 1

    ensure_mysql_database_exists()
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        seed_initial_data(db, seed_curriculum=False, include_demo_users=False)

        user = db.query(User).filter(User.username == username).first()
        if user is None:
            user = User(
                username=username,
                email=email,
                full_name=args.full_name.strip(),
                password_hash=hash_password(password),
                role="admin",
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"[OK] Đã tạo tài khoản Admin mới: {user.username} ({user.email})")
        else:
            user.email = email
            user.full_name = args.full_name.strip()
            user.password_hash = hash_password(password)
            user.role = "admin"
            user.is_active = True
            db.commit()
            print(f"[OK] Đã cập nhật tài khoản Admin: {user.username} ({user.email})")

        if args.seed_roadmap and ROADMAP_CURRICULUM_PATH.exists():
            stats = load_curriculum_file(
                db,
                ROADMAP_CURRICULUM_PATH,
                instructor_id=user.id,
                allow_overwrite_others=True,
            )
            print(
                f"[OK] Đã nạp giáo án 6 lớp PY-G1..PY-G6: "
                f"+{stats['courses_created']} khóa mới ({stats['courses_updated']} cập nhật), "
                f"+{stats['topics_created']} chương, +{stats['lessons_created']} bài giảng, "
                f"+{stats['questions_created']} câu hỏi, +{stats['exercises_created']} bài code."
            )
    finally:
        db.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
