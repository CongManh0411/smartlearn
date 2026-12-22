from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from sqlalchemy.orm import Session
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from app import config as app_config
from app.api.v1 import router as api_v1_router
from app.config import (
    APP_NAME,
    BASE_DIR,
    COOKIE_SECURE,
    ENABLE_API_DOCS,
    ENABLE_LEGACY_ROUTES,
    PUBLIC_BASE_URL,
    SECRET_KEY,
    SESSION_COOKIE_NAME,
    SESSION_MAX_AGE,
    validate_production_config,
)
from app.database import (
    Base,
    SessionLocal,
    engine,
    ensure_mysql_database_exists,
    ensure_schema_columns,
    get_db,
)
from app.hardening import (
    CSRFOriginMiddleware,
    RateLimitMiddleware,
    SecurityHeadersAndLoggingMiddleware,
    configure_logging,
    logger,
)
from app.routers import assessment, auth, dashboard, instructor, learning
from app.seed import seed_initial_data

configure_logging()

APP_DIR = Path(__file__).resolve().parent
FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "dist"
templates = Jinja2Templates(directory=str(APP_DIR / "templates"))

_HTTP_STATUS_CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    405: "METHOD_NOT_ALLOWED",
    409: "CONFLICT",
    413: "PAYLOAD_TOO_LARGE",
    422: "VALIDATION_ERROR",
    429: "RATE_LIMITED",
    500: "INTERNAL_ERROR",
    503: "SERVICE_UNAVAILABLE",
}

_DEFAULT_VI_MESSAGES = {
    "Not Found": "Không tìm thấy tài nguyên yêu cầu.",
    "Method Not Allowed": "Phương thức HTTP không được hỗ trợ.",
}


def _build_api_error_json(
    status_code: int,
    message: str,
    code: str | None = None,
    fields: list[dict[str, str]] | None = None,
) -> JSONResponse:
    error_code = code or _HTTP_STATUS_CODES.get(status_code, "HTTP_ERROR")
    return JSONResponse(
        status_code=status_code,
        content={
            "detail": message,
            "error": {
                "code": error_code,
                "message": message,
                "status": status_code,
                "fields": fields or [],
            },
        },
    )


def _bootstrap_production_admin_if_configured() -> None:
    """
    Hỗ trợ khởi tạo tự động tài khoản Admin mạnh & giáo án 6 lớp trên các nền tảng Cloud miễn phí
    (như Render Free) không có SSH/Shell. Chỉ chạy khi khai báo đủ BOOTSTRAP_ADMIN_* trong biến môi trường.
    """
    username = app_config.BOOTSTRAP_ADMIN_USERNAME
    email = app_config.BOOTSTRAP_ADMIN_EMAIL
    password = app_config.BOOTSTRAP_ADMIN_PASSWORD
    if not (username and email and password):
        return
    if len(password) < max(8, app_config.MIN_PASSWORD_LENGTH):
        logger.warning("Bỏ qua BOOTSTRAP_ADMIN: mật khẩu ngắn hơn %s ký tự.", app_config.MIN_PASSWORD_LENGTH)
        return

    from app.models import Course, User
    from app.security import hash_password
    from app.seed import ROADMAP_CURRICULUM_PATH
    from app.services.json_importer import load_curriculum_file

    db = SessionLocal()
    try:
        seed_initial_data(db, seed_curriculum=False, include_demo_users=False)
        admin_user = db.query(User).filter(User.username == username).first()
        if admin_user is None:
            admin_user = User(
                username=username,
                email=email,
                full_name=app_config.BOOTSTRAP_ADMIN_FULL_NAME or "Quản trị viên SmartLearn",
                password_hash=hash_password(password),
                role="admin",
                is_active=True,
            )
            db.add(admin_user)
            db.commit()
            db.refresh(admin_user)
            logger.info("Đã khởi tạo tài khoản Admin production: %s", username)

        if (
            app_config.AUTO_BOOTSTRAP_ROADMAP
            and ROADMAP_CURRICULUM_PATH.exists()
            and db.query(Course).count() == 0
        ):
            load_curriculum_file(
                db,
                ROADMAP_CURRICULUM_PATH,
                instructor_id=admin_user.id,
                allow_overwrite_others=True,
            )
            logger.info("Đã tự động nạp bộ giáo án 6 lớp PY-G1..PY-G6.")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not getattr(app.state, "skip_db_init", False):
        validate_production_config()
        if app_config.AUTO_INIT_DB:
            ensure_mysql_database_exists()
            Base.metadata.create_all(bind=engine)
            ensure_schema_columns(engine)
            db = SessionLocal()
            try:
                seed_initial_data(
                    db,
                    curriculum_mode="roadmap",
                    include_demo_users=app_config.AUTO_SEED_DEMO_USERS,
                )
            finally:
                db.close()
            _bootstrap_production_admin_if_configured()
    yield


app = FastAPI(
    title=APP_NAME,
    lifespan=lifespan,
    docs_url="/docs" if ENABLE_API_DOCS else None,
    redoc_url="/redoc" if ENABLE_API_DOCS else None,
    openapi_url="/openapi.json" if ENABLE_API_DOCS else None,
)

app.add_middleware(SecurityHeadersAndLoggingMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(CSRFOriginMiddleware)
app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie=SESSION_COOKIE_NAME,
    max_age=SESSION_MAX_AGE,
    same_site="lax",
    https_only=COOKIE_SECURE,
)

app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")
if (FRONTEND_DIST_DIR / "assets").is_dir():
    app.mount(
        "/assets",
        StaticFiles(directory=str(FRONTEND_DIST_DIR / "assets")),
        name="spa-assets",
    )

app.include_router(api_v1_router)
# Các API JSON của coding lab & analytics vẫn dùng chung với SPA ở /api/*
app.include_router(dashboard.router)
app.include_router(assessment.router)
app.include_router(instructor.api_router)
if ENABLE_LEGACY_ROUTES:
    app.include_router(auth.router)
    app.include_router(instructor.router)
    app.include_router(learning.router)


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Health check failed: database unreachable")
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "app": APP_NAME,
                "database": "unreachable",
            },
        )
    return {
        "status": "ok",
        "app": APP_NAME,
        "stage": 8,
        "dialect": engine.dialect.name,
        "database": "ok",
        "tables": len(Base.metadata.tables),
    }


@app.get("/robots.txt", include_in_schema=False)
def robots_txt():
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Allow: /app/login\n"
        "Allow: /app/register\n"
        "Allow: /app/terms\n"
        "Allow: /app/privacy\n"
        "Disallow: /api/\n"
        "Disallow: /admin\n"
        "Disallow: /instructor\n"
        f"Sitemap: {PUBLIC_BASE_URL}/sitemap.xml\n"
    )
    return PlainTextResponse(content, media_type="text/plain; charset=utf-8")


@app.get("/sitemap.xml", include_in_schema=False)
def sitemap_xml():
    urls = [
        f"{PUBLIC_BASE_URL}/",
        f"{PUBLIC_BASE_URL}/app/login",
        f"{PUBLIC_BASE_URL}/app/register",
        f"{PUBLIC_BASE_URL}/app/terms",
        f"{PUBLIC_BASE_URL}/app/privacy",
    ]
    items = "".join(f"<url><loc>{u}</loc></url>" for u in urls)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"{items}"
        "</urlset>"
    )
    return PlainTextResponse(xml, media_type="application/xml; charset=utf-8")


@app.get("/favicon.svg", include_in_schema=False)
def spa_favicon():
    fav = FRONTEND_DIST_DIR / "favicon.svg"
    if fav.is_file():
        return FileResponse(fav, media_type="image/svg+xml")
    raise StarletteHTTPException(status_code=404, detail="Not Found")


def _serve_spa_index_or_asset(full_path: str = ""):
    index_file = FRONTEND_DIST_DIR / "index.html"
    if not index_file.is_file():
        return HTMLResponse(
            status_code=503,
            content=(
                "<!doctype html><html lang='vi'><meta charset='utf-8'>"
                "<title>SmartLearn SPA chưa được build</title>"
                "<body style='font-family:sans-serif;padding:2rem'>"
                "<h2>Chưa tìm thấy bản build React SPA (<code>frontend/dist</code>)</h2>"
                "<p>Hãy chạy <code>cd frontend &amp;&amp; npm run build</code> rồi tải lại trang.</p>"
                "</body></html>"
            ),
        )

    if full_path:
        dist_root = FRONTEND_DIST_DIR.resolve()
        candidate = (FRONTEND_DIST_DIR / full_path).resolve()
        if candidate.is_relative_to(dist_root) and candidate.is_file():
            return FileResponse(candidate)

    return FileResponse(index_file, media_type="text/html")


@app.get("/app", include_in_schema=False)
def serve_react_spa_root():
    return _serve_spa_index_or_asset()


@app.get("/app/{full_path:path}", include_in_schema=False)
def serve_react_spa_catchall(full_path: str):
    return _serve_spa_index_or_asset(full_path)


@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    raw_detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    detail_msg = _DEFAULT_VI_MESSAGES.get(raw_detail, raw_detail)

    if request.url.path.startswith("/api/"):
        return _build_api_error_json(status_code=exc.status_code, message=detail_msg)
    if exc.status_code == 401:
        login_url = "/auth/login" if ENABLE_LEGACY_ROUTES else "/app/login"
        return RedirectResponse(url=login_url, status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="error.html",
        context={
            "user": None,
            "status_code": exc.status_code,
            "detail": detail_msg,
            "flashes": [],
        },
        status_code=exc.status_code,
    )


@app.exception_handler(RequestValidationError)
async def custom_validation_exception_handler(request: Request, exc: RequestValidationError):
    if request.url.path.startswith("/api/"):
        fields: list[dict[str, str]] = []
        for err in exc.errors():
            loc_parts = [
                str(part) for part in err.get("loc", ()) if part not in ("body", "query", "path")
            ]
            field_name = ".".join(loc_parts) or "payload"
            fields.append(
                {
                    "field": field_name,
                    "message": str(err.get("msg", "Giá trị không hợp lệ.")),
                }
            )
        summary = "Dữ liệu gửi lên không đúng định dạng yêu cầu."
        return _build_api_error_json(
            status_code=422,
            message=summary,
            code="VALIDATION_ERROR",
            fields=fields,
        )
    return await request_validation_exception_handler(request, exc)


@app.exception_handler(Exception)
async def global_unexpected_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    msg = "Hệ thống đang gặp sự cố tạm thời. Vui lòng thử lại sau."
    if request.url.path.startswith("/api/"):
        return _build_api_error_json(
            status_code=500,
            message=msg,
            code="INTERNAL_ERROR",
        )
    return templates.TemplateResponse(
        request=request,
        name="error.html",
        context={
            "user": None,
            "status_code": 500,
            "detail": msg,
            "flashes": [],
        },
        status_code=500,
    )
