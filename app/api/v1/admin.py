import math
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import case, func, or_
from sqlalchemy.orm import Session

from app import config as app_config
from app.database import get_db
from app.models import Course, Lesson, SystemSetting, Topic, USER_ROLES, User
from app.schemas.admin import (
    AdminChangeRoleRequest,
    AdminCreateUserRequest,
    AdminUpdateSettingsRequest,
)
from app.schemas.auth import UserOut
from app.security import hash_password, require_roles

router = APIRouter(prefix="/admin", tags=["api-v1-admin"])

_UNIT_INTERVAL_SETTINGS = {"theory_weight", "code_weight", "confidence_threshold"}
_PERCENT_SETTINGS = {"mastery_threshold", "theory_floor", "code_floor"}
_POSITIVE_INT_SETTINGS = {"min_theory_questions", "min_code_exercises"}


@router.get("/dashboard")
def api_admin_dashboard(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200),
    role: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    # 1. Tổng hợp số lượng người dùng bằng 1 truy vấn SQL duy nhất (tránh tải toàn bộ bảng users vào RAM)
    counts_row = db.query(
        func.count(User.id).label("total"),
        func.sum(case((User.role == "admin", 1), else_=0)).label("admin"),
        func.sum(case((User.role == "instructor", 1), else_=0)).label("instructor"),
        func.sum(case((User.role == "student", 1), else_=0)).label("student"),
        func.sum(case((User.is_active.is_(True), 1), else_=0)).label("active"),
    ).one()

    role_counts = {
        "total": int(counts_row.total or 0),
        "admin": int(counts_row.admin or 0),
        "instructor": int(counts_row.instructor or 0),
        "student": int(counts_row.student or 0),
        "active": int(counts_row.active or 0),
    }

    # 2. Lọc & phân trang danh sách người dùng phía máy chủ
    user_query = db.query(User)
    if role and role in USER_ROLES:
        user_query = user_query.filter(User.role == role)
    if q and q.strip():
        like_term = f"%{q.strip().lower()}%"
        user_query = user_query.filter(
            or_(
                func.lower(User.username).like(like_term),
                func.lower(User.full_name).like(like_term),
                func.lower(User.email).like(like_term),
            )
        )

    filtered_total = user_query.count()
    total_pages = max(1, math.ceil(filtered_total / page_size))
    safe_page = min(page, total_pages)
    paged_users = (
        user_query.order_by(User.id.asc())
        .offset((safe_page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    # 3. Nạp cấu hình và khóa học kèm đếm batch GROUP BY (không N+1)
    settings = db.query(SystemSetting).order_by(SystemSetting.setting_key.asc()).all()
    courses = db.query(Course).order_by(Course.id.asc()).all()

    instructor_ids = list({c.instructor_id for c in courses})
    instructor_map = (
        {
            u.id: u.full_name
            for u in db.query(User.id, User.full_name).filter(User.id.in_(instructor_ids)).all()
        }
        if instructor_ids
        else {}
    )

    topic_counts = {
        cid: int(cnt)
        for cid, cnt in db.query(Topic.course_id, func.count(Topic.id))
        .group_by(Topic.course_id)
        .all()
    }
    lesson_counts = {
        cid: int(cnt)
        for cid, cnt in db.query(Topic.course_id, func.count(Lesson.id))
        .join(Lesson, Lesson.topic_id == Topic.id)
        .group_by(Topic.course_id)
        .all()
    }

    admin_courses: list[dict[str, Any]] = [
        {
            "id": c.id,
            "code": c.code,
            "title": c.title,
            "is_published": c.is_published,
            "instructor_id": c.instructor_id,
            "instructor_name": instructor_map.get(c.instructor_id, "N/A"),
            "topic_count": topic_counts.get(c.id, 0),
            "lesson_count": lesson_counts.get(c.id, 0),
        }
        for c in courses
    ]

    return {
        "current_admin_id": admin.id,
        "role_counts": role_counts,
        "users": [UserOut.model_validate(u).model_dump() for u in paged_users],
        "pagination": {
            "page": safe_page,
            "page_size": page_size,
            "total": filtered_total,
            "total_pages": total_pages,
        },
        "settings": [
            {
                "setting_key": s.setting_key,
                "setting_value": s.setting_value,
                "description": s.description,
                "updated_at": s.updated_at.isoformat() if s.updated_at else None,
            }
            for s in settings
        ],
        "courses": admin_courses,
    }


@router.post("/users", status_code=status.HTTP_201_CREATED)
def api_admin_create_user(
    payload: AdminCreateUserRequest,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    _ = admin
    username_clean = payload.username.strip().lower()
    email_clean = payload.email.strip().lower()
    full_name_clean = payload.full_name.strip()

    if payload.role not in USER_ROLES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vai trò không hợp lệ.",
        )

    if len(username_clean) < 3 or not full_name_clean:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên đăng nhập (tối thiểu 3 ký tự) và họ tên không được để trống.",
        )

    if "@" not in email_clean or "." not in email_clean.split("@")[-1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Địa chỉ email không hợp lệ.",
        )

    min_len = app_config.MIN_PASSWORD_LENGTH
    if len(payload.password) < min_len:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mật khẩu phải có ít nhất {min_len} ký tự.",
        )

    exists = (
        db.query(User)
        .filter(or_(User.username == username_clean, User.email == email_clean))
        .first()
    )
    if exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Tên đăng nhập hoặc email đã tồn tại.",
        )

    new_user = User(
        username=username_clean,
        email=email_clean,
        full_name=full_name_clean,
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": f"Đã tạo tài khoản '{username_clean}' với vai trò {payload.role}.",
        "user": UserOut.model_validate(new_user),
    }


@router.post("/users/{user_id}/toggle-active")
def api_admin_toggle_user_active(
    user_id: int,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng.",
        )

    if target.id == admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bạn không thể tự khóa tài khoản Quản trị viên đang đăng nhập.",
        )

    target.is_active = not target.is_active
    db.commit()
    state_label = "mở khóa" if target.is_active else "khóa"
    return {
        "message": f"Đã {state_label} tài khoản '{target.username}'.",
        "user_id": target.id,
        "is_active": target.is_active,
    }


@router.put("/users/{user_id}/role")
def api_admin_change_user_role(
    user_id: int,
    payload: AdminChangeRoleRequest,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    target = db.get(User, user_id)
    if not target or payload.role not in USER_ROLES:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy người dùng hoặc vai trò không hợp lệ.",
        )

    if target.id == admin.id and payload.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Không thể tự hạ quyền Quản trị viên của chính mình.",
        )

    target.role = payload.role
    db.commit()
    return {
        "message": f"Đã cập nhật vai trò của '{target.username}' thành {payload.role}.",
        "user_id": target.id,
        "role": target.role,
    }


def _validate_setting_value(key: str, raw_val: str) -> str:
    clean_val = str(raw_val).strip()
    if not clean_val:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Tham số '{key}' không được để trống.",
        )
    if key in _UNIT_INTERVAL_SETTINGS:
        try:
            num = float(clean_val)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tham số '{key}' phải là số thực trong khoảng [0, 1].",
            ) from exc
        if not (0.0 <= num <= 1.0):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tham số '{key}' phải nằm trong khoảng 0 đến 1.",
            )
    elif key in _PERCENT_SETTINGS:
        try:
            num = float(clean_val)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tham số '{key}' phải là số thực trong khoảng [0, 100].",
            ) from exc
        if not (0.0 <= num <= 100.0):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tham số '{key}' phải nằm trong khoảng 0 đến 100.",
            )
    elif key in _POSITIVE_INT_SETTINGS:
        try:
            num_int = int(clean_val)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tham số '{key}' phải là số nguyên dương (>= 1).",
            ) from exc
        if num_int < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tham số '{key}' phải lớn hơn hoặc bằng 1.",
            )
    return clean_val


@router.put("/settings")
def api_admin_update_settings(
    payload: AdminUpdateSettingsRequest,
    admin: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    _ = admin
    updated_count = 0
    for key, value in payload.settings.items():
        setting = db.get(SystemSetting, key)
        if not setting:
            continue
        clean_val = _validate_setting_value(key, value)
        if clean_val != setting.setting_value:
            setting.setting_value = clean_val
            updated_count += 1
    db.commit()
    return {
        "message": f"Đã lưu cấu hình ngưỡng hệ thống ({updated_count} tham số thay đổi).",
        "updated_count": updated_count,
    }
