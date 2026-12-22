from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app import config as app_config
from app.database import get_db
from app.hardening import (
    create_password_reset_token,
    send_password_reset_email,
    token_matches_user_password,
    verify_password_reset_token,
)
from app.models import User
from app.schemas.auth import (
    AuthResponse,
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UpdateProfileRequest,
    UserOut,
)
from app.schemas.common import MessageResponse
from app.security import get_current_user, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["api-v1-auth"])


def _validate_email_format(email_clean: str) -> bool:
    if "@" not in email_clean:
        return False
    local, _, domain = email_clean.partition("@")
    return bool(local) and "." in domain and not domain.startswith(".") and not domain.endswith(".")


@router.post("/login", response_model=AuthResponse)
def api_login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    identifier = payload.username.strip()
    if not identifier or not payload.password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.",
        )

    user = (
        db.query(User)
        .filter(or_(User.username == identifier, User.email == identifier))
        .first()
    )
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tên đăng nhập hoặc mật khẩu không chính xác.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản này đang bị khóa. Vui lòng liên hệ Quản trị viên.",
        )

    request.session["user_id"] = user.id
    request.session["user_role"] = user.role
    return AuthResponse(
        user=UserOut.model_validate(user),
        message=f"Chào mừng {user.full_name} quay trở lại SmartLearn!",
    )


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def api_register(
    payload: RegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    username_clean = payload.username.strip().lower()
    email_clean = payload.email.strip().lower()
    full_name_clean = payload.full_name.strip()

    if len(username_clean) < 3 or len(username_clean) > 64:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tên đăng nhập phải có từ 3 đến 64 ký tự.",
        )

    if not full_name_clean or len(full_name_clean) > 120:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Họ và tên không được để trống (tối đa 120 ký tự).",
        )

    if not _validate_email_format(email_clean):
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

    if payload.password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu xác nhận không khớp.",
        )

    existing = (
        db.query(User)
        .filter(or_(User.username == username_clean, User.email == email_clean))
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Tên đăng nhập hoặc email đã tồn tại trong hệ thống.",
        )

    new_user = User(
        username=username_clean,
        email=email_clean,
        full_name=full_name_clean,
        password_hash=hash_password(payload.password),
        role="student",  # Tự đăng ký luôn là student; chỉ Admin mới cấp quyền khác
        is_active=True,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    request.session["user_id"] = new_user.id
    request.session["user_role"] = new_user.role
    return AuthResponse(
        user=UserOut.model_validate(new_user),
        message="Đăng ký tài khoản thành công! Chào mừng bạn đến với SmartLearn.",
    )


@router.post("/logout", response_model=MessageResponse)
def api_logout(request: Request):
    request.session.clear()
    return MessageResponse(message="Bạn đã đăng xuất khỏi hệ thống.")


@router.get("/me", response_model=UserOut)
def api_me(user: User = Depends(get_current_user)):
    return UserOut.model_validate(user)


@router.put("/profile", response_model=AuthResponse)
def api_update_profile(
    payload: UpdateProfileRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    full_name_clean = payload.full_name.strip()
    email_clean = payload.email.strip().lower()

    if not full_name_clean or len(full_name_clean) > 120:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Họ và tên không được để trống (tối đa 120 ký tự).",
        )

    if not _validate_email_format(email_clean):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Địa chỉ email không hợp lệ.",
        )

    dup = (
        db.query(User)
        .filter(User.email == email_clean, User.id != user.id)
        .first()
    )
    if dup:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Địa chỉ email này đã được tài khoản khác sử dụng.",
        )

    user.full_name = full_name_clean
    user.email = email_clean
    db.commit()
    db.refresh(user)
    return AuthResponse(
        user=UserOut.model_validate(user),
        message="Đã cập nhật thông tin tài khoản thành công.",
    )


@router.post("/change-password", response_model=MessageResponse)
def api_change_password(
    payload: ChangePasswordRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu hiện tại không chính xác.",
        )

    min_len = app_config.MIN_PASSWORD_LENGTH
    if len(payload.new_password) < min_len:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mật khẩu mới phải có ít nhất {min_len} ký tự.",
        )

    if payload.new_password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu xác nhận không khớp.",
        )

    if payload.new_password == payload.current_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu mới phải khác mật khẩu hiện tại.",
        )

    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return MessageResponse(message="Đổi mật khẩu thành công.")


@router.post("/forgot-password")
def api_forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    email_clean = payload.email.strip().lower()
    if not _validate_email_format(email_clean):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Vui lòng nhập địa chỉ email hợp lệ.",
        )

    # Luôn trả cùng thông báo để tránh lộ danh sách email đã đăng ký (anti-enumeration)
    generic_msg = (
        "Nếu email tồn tại trong hệ thống, liên kết đặt lại mật khẩu đã được gửi. "
        "Vui lòng kiểm tra hộp thư (kể cả mục Spam)."
    )
    from app.hardening import logger as _sl_logger

    user = db.query(User).filter(User.email == email_clean, User.is_active.is_(True)).first()
    if user:
        _sl_logger.info(
            "Forgot-password: tìm thấy user_id=%s email=%s — bắt đầu gửi email.",
            user.id,
            user.email,
        )
        token = create_password_reset_token(
            user_id=user.id,
            email=user.email,
            password_hash=user.password_hash,
        )
        base_url = app_config.PUBLIC_BASE_URL or str(request.base_url).rstrip("/")
        reset_url = f"{base_url}/app/reset-password?token={quote(token)}"
        send_password_reset_email(user.email, user.full_name, reset_url)
    else:
        _sl_logger.info(
            "Forgot-password: không tìm thấy tài khoản đang hoạt động cho email=%s.",
            email_clean,
        )

    return {"message": generic_msg}


@router.post("/reset-password", response_model=MessageResponse)
def api_reset_password(
    payload: ResetPasswordRequest,
    db: Session = Depends(get_db),
):
    token_data = verify_password_reset_token(payload.token)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Liên kết đặt lại mật khẩu không hợp lệ hoặc đã hết hạn.",
        )

    min_len = app_config.MIN_PASSWORD_LENGTH
    if len(payload.new_password) < min_len:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Mật khẩu mới phải có ít nhất {min_len} ký tự.",
        )

    if payload.new_password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mật khẩu xác nhận không khớp.",
        )

    user = db.get(User, int(token_data["uid"]))
    if (
        not user
        or not user.is_active
        or user.email.strip().lower() != token_data.get("email")
        or not token_matches_user_password(token_data, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Liên kết đặt lại mật khẩu đã được sử dụng hoặc không còn hiệu lực.",
        )

    user.password_hash = hash_password(payload.new_password)
    db.commit()
    return MessageResponse(message="Đặt lại mật khẩu thành công! Bạn có thể đăng nhập bằng mật khẩu mới.")


@router.get("/config")
def api_auth_config():
    return {
        "show_demo_accounts": bool(app_config.SHOW_DEMO_ACCOUNTS),
    }


@router.get("/demo-accounts")
def api_demo_accounts():
    """Chỉ trả danh sách tài khoản dùng thử khi SHOW_DEMO_ACCOUNTS=true; tránh hardcode mật khẩu trong JS bundle."""
    if not app_config.SHOW_DEMO_ACCOUNTS:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chức năng tài khoản dùng thử không khả dụng.",
        )
    return {
        "accounts": [
            {"label": "Sinh viên", "username": "student", "password": "student123"},
            {"label": "Giảng viên", "username": "instructor", "password": "instructor123"},
            {"label": "Quản trị", "username": "admin", "password": "admin123"},
        ]
    }
