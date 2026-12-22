"""
Lớp bảo mật, kiểm soát tần suất, ghi log có cấu trúc, cache ngắn hạn và đặt lại mật khẩu cho Production.
"""

from __future__ import annotations

import json
import logging
import smtplib
import threading
import time
import urllib.error
import urllib.request
import uuid
from collections import deque
from email.message import EmailMessage
from typing import Any, Optional
from urllib.parse import urlparse

from fastapi import Request
from fastapi.responses import JSONResponse
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from starlette.middleware.base import BaseHTTPMiddleware

from app import config as app_config

logger = logging.getLogger("smartlearn")


def configure_logging() -> None:
    """Thiết lập logging chuẩn cho ứng dụng mà không nhân đôi handler."""
    level = getattr(logging, app_config.LOG_LEVEL, logging.INFO)
    root = logging.getLogger("smartlearn")
    root.setLevel(level)
    if not root.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s %(levelname)s [%(name)s] %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
        handler.setFormatter(formatter)
        root.addHandler(handler)


# ---------------------------------------------------------------------------
# 1. Sliding-window Rate Limiter (In-Memory mặc định + Redis tùy chọn)
# ---------------------------------------------------------------------------
_redis_client_lock = threading.Lock()
_redis_client: Any = None
_redis_client_url: Optional[str] = None


def _get_redis_client() -> Any:
    """Khởi tạo Redis client lười (lazy) nếu có cấu hình REDIS_URL và đã cài package `redis`."""
    global _redis_client, _redis_client_url
    url = getattr(app_config, "REDIS_URL", "")
    if not url:
        return None
    with _redis_client_lock:
        if _redis_client is not None and _redis_client_url == url:
            return _redis_client
        try:
            import redis  # type: ignore[import-not-found]

            client = redis.Redis.from_url(
                url,
                decode_responses=True,
                socket_connect_timeout=1.5,
                socket_timeout=1.5,
            )
            _redis_client = client
            _redis_client_url = url
            return client
        except Exception as exc:
            logger.warning("Không thể khởi tạo Redis client (%s); tạm dùng bộ nhớ cục bộ.", exc)
            _redis_client = None
            _redis_client_url = url
            return None


class SlidingWindowRateLimiter:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._buckets: dict[str, deque[float]] = {}
        self._last_prune = time.monotonic()

    def clear(self) -> None:
        with self._lock:
            self._buckets.clear()

    def check(self, key: str, limit: int, window_sec: int) -> tuple[bool, int]:
        """Trả về (allowed, retry_after_sec). Ưu tiên Redis nếu có REDIS_URL, fallback in-memory."""
        r = _get_redis_client()
        if r is not None:
            redis_key = f"smartlearn:rl:{key}"
            try:
                pipe = r.pipeline()
                pipe.incr(redis_key)
                pipe.ttl(redis_key)
                count, ttl = pipe.execute()
                if ttl is None or ttl < 0:
                    r.expire(redis_key, window_sec)
                    ttl = window_sec
                if int(count) > limit:
                    return False, max(1, int(ttl))
                return True, 0
            except Exception as exc:
                logger.warning("Lỗi Redis rate limit (%s); fallback sang in-memory.", exc)

        now = time.monotonic()
        cutoff = now - window_sec
        with self._lock:
            if now - self._last_prune > 300:
                stale_keys = [
                    k for k, q in self._buckets.items() if not q or q[-1] < cutoff
                ]
                for k in stale_keys:
                    self._buckets.pop(k, None)
                self._last_prune = now

            q = self._buckets.setdefault(key, deque())
            while q and q[0] <= cutoff:
                q.popleft()

            if len(q) >= limit:
                retry_after = max(1, int(window_sec - (now - q[0])) + 1)
                return False, retry_after

            q.append(now)
            return True, 0


rate_limiter = SlidingWindowRateLimiter()

# Quy tắc giới hạn tần suất theo (METHOD, path_prefix) -> (max_requests, window_seconds)
RATE_LIMIT_RULES: list[tuple[str, str, int, int]] = [
    ("POST", "/api/v1/auth/login", 15, 60),
    ("POST", "/auth/login", 15, 60),
    ("POST", "/api/v1/auth/register", 8, 300),
    ("POST", "/auth/register", 8, 300),
    ("POST", "/api/v1/auth/forgot-password", 5, 300),
    ("POST", "/api/v1/auth/reset-password", 10, 300),
    ("POST", "/api/v1/auth/change-password", 10, 300),
    ("POST", "/api/coding/", 45, 60),
]


def _resolve_client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        first_ip = forwarded.split(",")[0].strip()
        if first_ip:
            return first_ip
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def _match_rate_limit_rule(method: str, path: str) -> Optional[tuple[str, int, int]]:
    m = method.upper()
    for rule_method, prefix, limit, window_sec in RATE_LIMIT_RULES:
        if m == rule_method and path.startswith(prefix):
            return prefix, limit, window_sec
    return None


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if app_config.RATE_LIMIT_ENABLED:
            matched = _match_rate_limit_rule(request.method, request.url.path)
            if matched is not None:
                prefix, limit, window_sec = matched
                ip = _resolve_client_ip(request)
                allowed, retry_after = rate_limiter.check(
                    key=f"{ip}:{request.method}:{prefix}",
                    limit=limit,
                    window_sec=window_sec,
                )
                if not allowed:
                    msg = f"Bạn gửi quá nhiều yêu cầu. Vui lòng thử lại sau {retry_after} giây."
                    return JSONResponse(
                        status_code=429,
                        headers={"Retry-After": str(retry_after)},
                        content={
                            "detail": msg,
                            "error": {
                                "code": "RATE_LIMITED",
                                "message": msg,
                                "status": 429,
                                "fields": [],
                            },
                        },
                    )
        return await call_next(request)


# ---------------------------------------------------------------------------
# 2. CSRF Origin / Referer Middleware cho các request thay đổi dữ liệu
# ---------------------------------------------------------------------------
_MUTATING_METHODS = {"POST", "PUT", "PATCH", "DELETE"}


def _extract_origin(header_val: Optional[str]) -> Optional[str]:
    if not header_val:
        return None
    parsed = urlparse(header_val.strip())
    if not parsed.scheme or not parsed.netloc:
        return None
    return f"{parsed.scheme.lower()}://{parsed.netloc.lower()}"


class CSRFOriginMiddleware(BaseHTTPMiddleware):
    """
    Chống CSRF cho ứng dụng dùng Session Cookie:
    - Nếu request có header Origin hoặc Referer khác host hiện tại và không nằm trong TRUSTED_ORIGINS -> chặn 403.
    - Khi CSRF_ORIGIN_CHECK=true (mặc định ở Production), yêu cầu request thay đổi trạng thái từ trình duyệt
      phải khớp Origin/Referer hợp lệ (hoặc cùng origin).
    """

    async def dispatch(self, request: Request, call_next):
        if request.method.upper() in _MUTATING_METHODS:
            origin_header = request.headers.get("origin")
            referer_header = request.headers.get("referer")
            candidate = _extract_origin(origin_header) or _extract_origin(referer_header)

            allowed_origins = {o.lower() for o in app_config.TRUSTED_ORIGINS}
            req_host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").strip().lower()
            req_proto = (
                request.headers.get("x-forwarded-proto")
                or request.url.scheme
                or "http"
            ).split(",")[0].strip().lower()
            if req_host:
                allowed_origins.add(f"{req_proto}://{req_host}")
                allowed_origins.add(f"https://{req_host}")
                allowed_origins.add(f"http://{req_host}")

            if candidate is not None and candidate not in allowed_origins:
                msg = "Yêu cầu bị từ chối do nguồn gốc (Origin) không hợp lệ."
                return JSONResponse(
                    status_code=403,
                    content={
                        "detail": msg,
                        "error": {
                            "code": "CSRF_FORBIDDEN",
                            "message": msg,
                            "status": 403,
                            "fields": [],
                        },
                    },
                )

            if app_config.CSRF_ORIGIN_CHECK and candidate is None:
                # Cho phép non-browser client không gửi cookie phiên; nếu đã có session cookie thì bắt buộc có Origin/Referer
                if app_config.SESSION_COOKIE_NAME in request.cookies:
                    msg = "Thiếu thông tin xác thực nguồn gốc (Origin/Referer) cho phiên làm việc."
                    return JSONResponse(
                        status_code=403,
                        content={
                            "detail": msg,
                            "error": {
                                "code": "CSRF_FORBIDDEN",
                                "message": msg,
                                "status": 403,
                                "fields": [],
                            },
                        },
                    )

        return await call_next(request)


# ---------------------------------------------------------------------------
# 3. Security Headers, Static Immutable Caching & Request Logging Middleware
# ---------------------------------------------------------------------------
class SecurityHeadersAndLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        req_id = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
        t0 = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

        response.headers.setdefault("X-Request-Id", req_id)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Permissions-Policy",
            "camera=(), microphone=(), geolocation=()",
        )

        is_https = (
            app_config.COOKIE_SECURE
            or request.url.scheme == "https"
            or request.headers.get("x-forwarded-proto", "").lower() == "https"
        )
        if is_https:
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=31536000; includeSubDomains",
            )

        path = request.url.path
        if path.startswith("/static/pyodide/") or path.startswith("/assets/"):
            response.headers.setdefault(
                "Cache-Control",
                "public, max-age=31536000, immutable",
            )
        elif path.startswith("/api/"):
            response.headers.setdefault("Cache-Control", "no-store")

        if path != "/health":
            logger.info(
                "req_id=%s method=%s path=%s status=%s duration_ms=%s ip=%s",
                req_id,
                request.method,
                path,
                response.status_code,
                elapsed_ms,
                _resolve_client_ip(request),
            )
        return response


# ---------------------------------------------------------------------------
# 4. Stateless Single-Use Password Reset Tokens (không cần thêm bảng CSDL)
# ---------------------------------------------------------------------------
def _reset_serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(app_config.SECRET_KEY, salt="smartlearn-password-reset-v1")


def _password_fingerprint(password_hash: str) -> str:
    return (password_hash or "")[-20:]


def create_password_reset_token(user_id: int, email: str, password_hash: str) -> str:
    """
    Sinh token đặt lại mật khẩu có chữ ký HMAC & hạn sử dụng.
    Nhúng dấu vân tay mật khẩu hiện tại để token tự động vô hiệu ngay sau khi đổi mật khẩu (single-use).
    """
    serializer = _reset_serializer()
    return serializer.dumps(
        {
            "uid": int(user_id),
            "email": email.strip().lower(),
            "fp": _password_fingerprint(password_hash),
        }
    )


def verify_password_reset_token(
    token: str,
    max_age: Optional[int] = None,
) -> Optional[dict[str, Any]]:
    serializer = _reset_serializer()
    effective_age = max_age if max_age is not None else app_config.PASSWORD_RESET_TOKEN_MAX_AGE
    try:
        data = serializer.loads(token.strip(), max_age=effective_age)
    except (BadSignature, SignatureExpired):
        return None
    if not isinstance(data, dict) or "uid" not in data or "fp" not in data:
        return None
    return data


def token_matches_user_password(token_data: dict[str, Any], current_password_hash: str) -> bool:
    return token_data.get("fp") == _password_fingerprint(current_password_hash)


def _send_via_mail_webhook(to_email: str, full_name: str, subject: str, body_text: str) -> bool:
    """Gửi email qua Google Apps Script Web App HTTPS (cổng 443 — miễn phí, không bị chặn trên Render Free)."""
    payload = {
        "secret": app_config.MAIL_WEBHOOK_SECRET,
        "to": to_email,
        "name": full_name,
        "subject": subject,
        "body": body_text,
    }
    req = urllib.request.Request(
        app_config.MAIL_WEBHOOK_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        logger.info("Đang gửi email đặt lại mật khẩu tới %s qua MAIL_WEBHOOK_URL", to_email)
        with urllib.request.urlopen(req, timeout=15) as resp:
            status_code = getattr(resp, "status", 200)
            resp_text = resp.read().decode("utf-8", errors="replace")[:200]
        if 200 <= status_code < 400 and '"ok":false' not in resp_text.replace(" ", "").lower():
            logger.info("Gửi email đặt lại mật khẩu thành công tới %s qua Webhook (status=%s)", to_email, status_code)
            return True
        logger.error("Webhook trả về lỗi khi gửi tới %s (status=%s): %s", to_email, status_code, resp_text)
        return False
    except Exception:
        logger.exception("Lỗi gọi MAIL_WEBHOOK_URL khi gửi email tới %s", to_email)
        return False


def _send_via_brevo_api(to_email: str, full_name: str, subject: str, body_text: str) -> bool:
    """Gửi email qua Brevo HTTPS API (cổng 443 — không bị chặn trên Render Free)."""
    sender_email = app_config.SMTP_FROM or app_config.SMTP_USER
    payload = {
        "sender": {"name": app_config.APP_NAME, "email": sender_email},
        "to": [{"email": to_email, "name": full_name}],
        "subject": subject,
        "textContent": body_text,
    }
    req = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "api-key": app_config.BREVO_API_KEY,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        logger.info("Đang gửi email đặt lại mật khẩu tới %s qua Brevo HTTPS API (sender=%s)", to_email, sender_email)
        with urllib.request.urlopen(req, timeout=12) as resp:
            status_code = getattr(resp, "status", 200)
        logger.info("Gửi email đặt lại mật khẩu thành công tới %s qua Brevo API (status=%s)", to_email, status_code)
        return 200 <= status_code < 300
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")[:300]
        logger.error("Lỗi Brevo API khi gửi tới %s (status=%s): %s", to_email, exc.code, err_body)
        return False
    except Exception:
        logger.exception("Lỗi kết nối Brevo API khi gửi tới %s", to_email)
        return False


def send_password_reset_email(to_email: str, full_name: str, reset_url: str) -> bool:
    """
    Gửi email đặt lại mật khẩu.
    - Ưu tiên Brevo HTTPS API (cổng 443) nếu có `BREVO_API_KEY`.
    - Nếu không, dùng SMTP nếu đã cấu hình `SMTP_HOST`.
    """
    subject = f"[{app_config.APP_NAME}] Yêu cầu đặt lại mật khẩu"
    body_text = (
        f"Xin chào {full_name},\n\n"
        f"Chúng tôi nhận được yêu cầu đặt lại mật khẩu cho tài khoản {app_config.APP_NAME} của bạn.\n"
        f"Hãy mở liên kết sau để tạo mật khẩu mới (có hiệu lực trong "
        f"{max(1, app_config.PASSWORD_RESET_TOKEN_MAX_AGE // 60)} phút):\n\n"
        f"{reset_url}\n\n"
        f"Nếu bạn không gửi yêu cầu này, hãy bỏ qua email này.\n"
        f"Trân trọng,\nĐội ngũ {app_config.APP_NAME}"
    )

    if app_config.MAIL_WEBHOOK_URL:
        return _send_via_mail_webhook(to_email, full_name, subject, body_text)

    if app_config.BREVO_API_KEY:
        return _send_via_brevo_api(to_email, full_name, subject, body_text)

    if not app_config.SMTP_HOST:
        if app_config.DEBUG:
            logger.info(
                "[DEV EMAIL] Password reset link for %s: %s",
                to_email,
                reset_url,
            )
        else:
            logger.warning(
                "BREVO_API_KEY và SMTP_HOST đều chưa được cấu hình — không thể gửi email đặt lại mật khẩu cho %s.",
                to_email,
            )
        return False

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = app_config.SMTP_FROM
    msg["To"] = to_email
    msg.set_content(body_text)

    try:
        logger.info(
            "Đang gửi email đặt lại mật khẩu tới %s qua SMTP host=%s port=%s tls=%s user=%s",
            to_email,
            app_config.SMTP_HOST,
            app_config.SMTP_PORT,
            app_config.SMTP_USE_TLS,
            app_config.SMTP_USER or "(empty)",
        )
        with smtplib.SMTP(app_config.SMTP_HOST, app_config.SMTP_PORT, timeout=10) as smtp:
            if app_config.SMTP_USE_TLS:
                smtp.starttls()
            if app_config.SMTP_USER:
                smtp.login(app_config.SMTP_USER, app_config.SMTP_PASSWORD)
            smtp.send_message(msg)
        logger.info("Gửi email đặt lại mật khẩu thành công tới %s", to_email)
        return True
    except Exception:
        logger.exception(
            "Lỗi gửi email đặt lại mật khẩu tới %s (host=%s port=%s)",
            to_email,
            app_config.SMTP_HOST,
            app_config.SMTP_PORT,
        )
        return False


# ---------------------------------------------------------------------------
# 5. Short-TTL Thread-Safe Cache cho Analytics nặng (In-Memory + Redis tùy chọn)
# ---------------------------------------------------------------------------
class SimpleTTLCache:
    def __init__(self, max_entries: int = 256) -> None:
        self._lock = threading.Lock()
        self._store: dict[Any, tuple[float, Any]] = {}
        self._max_entries = max_entries

    def _redis_key(self, key: Any) -> str:
        return f"smartlearn:cache:{json.dumps(key, sort_keys=True, default=str)}"

    def get(self, key: Any) -> Any:
        r = _get_redis_client()
        if r is not None:
            try:
                raw = r.get(self._redis_key(key))
                if raw is not None:
                    return json.loads(raw)
            except Exception as exc:
                logger.warning("Lỗi đọc Redis cache (%s); fallback sang in-memory.", exc)

        now = time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            expires_at, val = entry
            if now >= expires_at:
                self._store.pop(key, None)
                return None
            return val

    def set(self, key: Any, value: Any, ttl_sec: int) -> None:
        if ttl_sec <= 0:
            return
        r = _get_redis_client()
        if r is not None:
            try:
                r.setex(self._redis_key(key), ttl_sec, json.dumps(value, default=str))
                return
            except Exception as exc:
                logger.warning("Lỗi ghi Redis cache (%s); fallback sang in-memory.", exc)

        now = time.monotonic()
        with self._lock:
            if len(self._store) >= self._max_entries:
                expired = [k for k, (exp, _) in self._store.items() if now >= exp]
                for k in expired:
                    self._store.pop(k, None)
                if len(self._store) >= self._max_entries:
                    oldest_key = min(self._store, key=lambda k: self._store[k][0])
                    self._store.pop(oldest_key, None)
            self._store[key] = (now + ttl_sec, value)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


analytics_cache = SimpleTTLCache(max_entries=256)
