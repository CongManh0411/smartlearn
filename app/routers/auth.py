from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.security import (
    flash_message,
    get_current_user_optional,
    hash_password,
    pop_flashes,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["auth"])
templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))


def _role_home(role: str) -> str:
    if role == "admin":
        return "/admin"
    if role == "instructor":
        return "/instructor"
    return "/student"


@router.get("/login")
def login_page(
    request: Request,
    user: Optional[User] = Depends(get_current_user_optional),
):
    if user:
        return RedirectResponse(url=_role_home(user.role), status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="auth/login.html",
        context={"user": None, "flashes": pop_flashes(request)},
    )


@router.post("/login")
def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    identifier = username.strip()
    user = (
        db.query(User)
        .filter(or_(User.username == identifier, User.email == identifier))
        .first()
    )
    if not user or not verify_password(password, user.password_hash):
        flash_message(request, "danger", "Tên đăng nhập hoặc mật khẩu không chính xác.")
        return RedirectResponse(url="/auth/login", status_code=303)

    if not user.is_active:
        flash_message(request, "warning", "Tài khoản này đang bị khóa. Vui lòng liên hệ Quản trị viên.")
        return RedirectResponse(url="/auth/login", status_code=303)

    request.session["user_id"] = user.id
    request.session["user_role"] = user.role
    flash_message(request, "success", f"Chào mừng {user.full_name} quay trở lại SmartLearn!")
    return RedirectResponse(url=_role_home(user.role), status_code=303)


@router.get("/register")
def register_page(
    request: Request,
    user: Optional[User] = Depends(get_current_user_optional),
):
    if user:
        return RedirectResponse(url=_role_home(user.role), status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="auth/register.html",
        context={"user": None, "flashes": pop_flashes(request)},
    )


@router.post("/register")
def register_submit(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    full_name: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    username_clean = username.strip().lower()
    email_clean = email.strip().lower()
    full_name_clean = full_name.strip()

    if len(username_clean) < 3:
        flash_message(request, "danger", "Tên đăng nhập phải có ít nhất 3 ký tự.")
        return RedirectResponse(url="/auth/register", status_code=303)

    if len(password) < 6:
        flash_message(request, "danger", "Mật khẩu phải có ít nhất 6 ký tự.")
        return RedirectResponse(url="/auth/register", status_code=303)

    if password != confirm_password:
        flash_message(request, "danger", "Mật khẩu xác nhận không khớp.")
        return RedirectResponse(url="/auth/register", status_code=303)

    existing = (
        db.query(User)
        .filter(or_(User.username == username_clean, User.email == email_clean))
        .first()
    )
    if existing:
        flash_message(request, "danger", "Tên đăng nhập hoặc email đã tồn tại trong hệ thống.")
        return RedirectResponse(url="/auth/register", status_code=303)

    new_user = User(
        username=username_clean,
        email=email_clean,
        full_name=full_name_clean,
        password_hash=hash_password(password),
        role="student",  # Self-registration is always student; Admin upgrades roles
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    request.session["user_id"] = new_user.id
    request.session["user_role"] = new_user.role
    flash_message(request, "success", "Đăng ký tài khoản Sinh viên thành công!")
    return RedirectResponse(url="/student", status_code=303)


@router.post("/logout")
def logout_submit(request: Request):
    request.session.clear()
    flash_message(request, "info", "Bạn đã đăng xuất khỏi hệ thống.")
    return RedirectResponse(url="/auth/login", status_code=303)
