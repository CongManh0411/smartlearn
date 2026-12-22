import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _env_int(name: str, default: int, minimum: int = 0) -> int:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return max(minimum, int(raw.strip()))
    except ValueError:
        return default


DEFAULT_SECRET_KEY = "smartlearn-dev-secret-change-in-production"

APP_NAME = os.getenv("APP_NAME", "SmartLearn")
DEBUG = _env_bool("DEBUG", True)
SHOW_DEMO_ACCOUNTS = _env_bool("SHOW_DEMO_ACCOUNTS", DEBUG)
SECRET_KEY = os.getenv("SECRET_KEY", DEFAULT_SECRET_KEY)

# Các cờ an toàn tự động khóa chặt khi DEBUG=false (Production)
COOKIE_SECURE = _env_bool("COOKIE_SECURE", not DEBUG)
ENABLE_API_DOCS = _env_bool("ENABLE_API_DOCS", DEBUG)
ENABLE_LEGACY_ROUTES = _env_bool("ENABLE_LEGACY_ROUTES", DEBUG)
AUTO_INIT_DB = _env_bool("AUTO_INIT_DB", DEBUG)
AUTO_SEED_DEMO_USERS = _env_bool("AUTO_SEED_DEMO_USERS", DEBUG)
RATE_LIMIT_ENABLED = _env_bool("RATE_LIMIT_ENABLED", not DEBUG)
CSRF_ORIGIN_CHECK = _env_bool("CSRF_ORIGIN_CHECK", not DEBUG)

MIN_PASSWORD_LENGTH = _env_int("MIN_PASSWORD_LENGTH", 8, minimum=6)
MAX_UPLOAD_SIZE_BYTES = _env_int("MAX_UPLOAD_SIZE_BYTES", 5 * 1024 * 1024, minimum=65536)
PASSWORD_RESET_TOKEN_MAX_AGE = _env_int("PASSWORD_RESET_TOKEN_MAX_AGE", 1800, minimum=300)
ANALYTICS_CACHE_TTL_SEC = _env_int("ANALYTICS_CACHE_TTL_SEC", 30, minimum=0)

PUBLIC_BASE_URL = os.getenv("PUBLIC_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
TRUSTED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv("TRUSTED_ORIGINS", PUBLIC_BASE_URL).split(",")
    if origin.strip()
]

# Cấu hình Google Apps Script HTTPS Webhook (miễn phí, không cần SĐT/tên miền, không bị chặn cổng 587)
MAIL_WEBHOOK_URL = os.getenv("MAIL_WEBHOOK_URL", "").strip()
MAIL_WEBHOOK_SECRET = os.getenv("MAIL_WEBHOOK_SECRET", "").strip()

# Cấu hình Brevo HTTPS API (ưu tiên trên Cloud miễn phí như Render bị chặn cổng SMTP 587/465)
BREVO_API_KEY = os.getenv("BREVO_API_KEY", "").strip()

# Cấu hình SMTP gửi email đặt lại mật khẩu (tùy chọn — nếu trống sẽ log an toàn khi DEBUG=true)
SMTP_HOST = os.getenv("SMTP_HOST", "").strip()
SMTP_PORT = _env_int("SMTP_PORT", 587, minimum=1)
SMTP_USER = os.getenv("SMTP_USER", "").strip()
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM = os.getenv("SMTP_FROM", "no-reply@smartlearn.vn").strip()
SMTP_USE_TLS = _env_bool("SMTP_USE_TLS", True)

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# (Tùy chọn) Redis URL để đồng bộ Rate Limit & Analytics Cache giữa nhiều Gunicorn workers
REDIS_URL = os.getenv("REDIS_URL", "").strip()

# Cấu hình MySQL & Connection Pool
MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = _env_int("MYSQL_PORT", 3306, minimum=1)
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "smartlearn")
MYSQL_SSL = _env_bool("MYSQL_SSL", False)
MYSQL_SSL_CA = os.getenv("MYSQL_SSL_CA", "").strip()

# Khởi tạo Admin & giáo án tự động cho các gói Cloud miễn phí không có SSH/Shell (ví dụ Render Free)
BOOTSTRAP_ADMIN_USERNAME = os.getenv("BOOTSTRAP_ADMIN_USERNAME", "").strip().lower()
BOOTSTRAP_ADMIN_EMAIL = os.getenv("BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
BOOTSTRAP_ADMIN_PASSWORD = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "")
BOOTSTRAP_ADMIN_FULL_NAME = os.getenv("BOOTSTRAP_ADMIN_FULL_NAME", "Quản trị viên SmartLearn").strip()
AUTO_BOOTSTRAP_ROADMAP = _env_bool("AUTO_BOOTSTRAP_ROADMAP", False)

DB_POOL_SIZE = _env_int("DB_POOL_SIZE", 10, minimum=1)
DB_MAX_OVERFLOW = _env_int("DB_MAX_OVERFLOW", 20, minimum=0)
DB_POOL_TIMEOUT = _env_int("DB_POOL_TIMEOUT", 30, minimum=5)


def build_mysql_url() -> str:
    user_enc = quote_plus(MYSQL_USER)
    pw_enc = quote_plus(MYSQL_PASSWORD)
    auth = f"{user_enc}:{pw_enc}" if MYSQL_PASSWORD else user_enc
    return f"mysql+pymysql://{auth}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}?charset=utf8mb4"


DATABASE_URL = os.getenv("DATABASE_URL") or build_mysql_url()

SESSION_COOKIE_NAME = "smartlearn_session"
SESSION_MAX_AGE = 60 * 60 * 24 * 7  # 7 days


def validate_production_config() -> None:
    """Chặn khởi động production nếu SECRET_KEY yếu hoặc vẫn giữ mặc định phát triển."""
    if DEBUG:
        return
    if not SECRET_KEY or SECRET_KEY == DEFAULT_SECRET_KEY or len(SECRET_KEY.strip()) < 32:
        raise RuntimeError(
            "Cấu hình không an toàn cho Production: SECRET_KEY phải được thiết lập ngẫu nhiên "
            "và có độ dài tối thiểu 32 ký tự khi DEBUG=false."
        )
    if not MAIL_WEBHOOK_URL and not BREVO_API_KEY and not SMTP_HOST:
        import logging

        logging.getLogger("smartlearn").warning(
            "Chưa cấu hình MAIL_WEBHOOK_URL / BREVO_API_KEY / SMTP_HOST ở Production — tính năng Quên mật khẩu sẽ không thể gửi email."
        )
