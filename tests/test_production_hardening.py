import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import config as app_config
from app.database import Base, get_db
from app.hardening import create_password_reset_token, rate_limiter
from app.main import app
from app.models import Course, User
from app.security import hash_password
from app.seed import seed_initial_data


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_hardening.db"
    test_engine = create_engine(
        f"sqlite:///{db_file.as_posix()}",
        connect_args={"check_same_thread": False},
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()
    seed_initial_data(db, seed_curriculum=False)
    db.close()

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    rate_limiter.clear()
    app.state.skip_db_init = True
    app.dependency_overrides[get_db] = override_get_db
    yield test_engine, TestingSessionLocal
    app.dependency_overrides.clear()
    app.state.skip_db_init = False
    rate_limiter.clear()
    test_engine.dispose()


@pytest.fixture()
def client(test_db):
    with TestClient(app) as c:
        yield c


def test_validate_production_config_rejects_weak_secret(monkeypatch):
    monkeypatch.setattr(app_config, "DEBUG", False)
    monkeypatch.setattr(app_config, "SECRET_KEY", app_config.DEFAULT_SECRET_KEY)
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        app_config.validate_production_config()

    monkeypatch.setattr(app_config, "SECRET_KEY", "short-secret")
    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        app_config.validate_production_config()

    monkeypatch.setattr(app_config, "SECRET_KEY", "a" * 48)
    app_config.validate_production_config()


def test_security_headers_seo_and_db_healthcheck(client):
    health = client.get("/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert body["database"] == "ok"
    assert health.headers.get("x-content-type-options") == "nosniff"
    assert health.headers.get("x-frame-options") == "DENY"
    assert health.headers.get("referrer-policy") == "strict-origin-when-cross-origin"
    assert "x-request-id" in health.headers

    robots = client.get("/robots.txt")
    assert robots.status_code == 200
    assert "Sitemap:" in robots.text

    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    assert "<urlset" in sitemap.text
    assert "/app/privacy" in sitemap.text


def test_landing_page_hides_demo_passwords_and_demo_endpoint_respects_flag(client, monkeypatch):
    monkeypatch.setattr(app_config, "SHOW_DEMO_ACCOUNTS", False)
    home = client.get("/")
    assert home.status_code == 200
    assert "admin123" not in home.text
    assert "Đồ án Cơ sở ngành" not in home.text

    monkeypatch.setattr(app_config, "ENABLE_LEGACY_ROUTES", False)
    prod_root = client.get("/", follow_redirects=False)
    assert prod_root.status_code == 302
    assert prod_root.headers["location"] == "/app"

    demo_off = client.get("/api/v1/auth/demo-accounts")
    assert demo_off.status_code == 404

    monkeypatch.setattr(app_config, "SHOW_DEMO_ACCOUNTS", True)
    demo_on = client.get("/api/v1/auth/demo-accounts")
    assert demo_on.status_code == 200
    assert len(demo_on.json()["accounts"]) == 3


def test_csrf_origin_blocks_foreign_origin_on_mutating_request(client):
    res = client.post(
        "/api/v1/auth/login",
        json={"username": "student", "password": "student123"},
        headers={"Origin": "https://evil-attacker.example"},
    )
    assert res.status_code == 403
    assert res.json()["error"]["code"] == "CSRF_FORBIDDEN"


def test_rate_limit_blocks_excessive_login_attempts(client, monkeypatch):
    monkeypatch.setattr(app_config, "RATE_LIMIT_ENABLED", True)
    rate_limiter.clear()
    for _ in range(15):
        r = client.post(
            "/api/v1/auth/login",
            json={"username": "student", "password": "wrong-password"},
        )
        assert r.status_code == 401

    blocked = client.post(
        "/api/v1/auth/login",
        json={"username": "student", "password": "wrong-password"},
    )
    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "RATE_LIMITED"
    assert "retry-after" in blocked.headers


def test_account_profile_change_password_and_single_use_reset_token(client, test_db):
    _, SessionLocal = test_db

    # Đăng nhập student
    login = client.post("/api/v1/auth/login", json={"username": "student", "password": "student123"})
    assert login.status_code == 200

    # Cập nhật họ tên & email
    upd = client.put(
        "/api/v1/auth/profile",
        json={"full_name": "Nguyễn Học Viên Mới", "email": "hocvien_moi@smartlearn.vn"},
    )
    assert upd.status_code == 200
    assert upd.json()["user"]["full_name"] == "Nguyễn Học Viên Mới"
    assert upd.json()["user"]["email"] == "hocvien_moi@smartlearn.vn"

    # Đổi mật khẩu
    bad_pw = client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "wrong",
            "new_password": "NewPassword@2026",
            "confirm_password": "NewPassword@2026",
        },
    )
    assert bad_pw.status_code == 400

    ok_pw = client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "student123",
            "new_password": "NewPassword@2026",
            "confirm_password": "NewPassword@2026",
        },
    )
    assert ok_pw.status_code == 200

    # Forgot password trả lời chung (chống dò email)
    fg = client.post("/api/v1/auth/forgot-password", json={"email": "khongtontai@example.com"})
    assert fg.status_code == 200

    # Reset password bằng token single-use
    db = SessionLocal()
    try:
        stu = db.query(User).filter(User.username == "student").one()
        token = create_password_reset_token(stu.id, stu.email, stu.password_hash)
    finally:
        db.close()

    reset_ok = client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": token,
            "new_password": "ResetPassword@2026",
            "confirm_password": "ResetPassword@2026",
        },
    )
    assert reset_ok.status_code == 200

    # Dùng lại chính token đó lần 2 phải bị từ chối (single-use)
    reset_reuse = client.post(
        "/api/v1/auth/reset-password",
        json={
            "token": token,
            "new_password": "AnotherPassword@2026",
            "confirm_password": "AnotherPassword@2026",
        },
    )
    assert reset_reuse.status_code == 400

    # Đăng nhập bằng mật khẩu mới thành công
    client.post("/api/v1/auth/logout")
    relogin = client.post(
        "/api/v1/auth/login",
        json={"username": "student", "password": "ResetPassword@2026"},
    )
    assert relogin.status_code == 200


def test_cross_instructor_json_import_overwrite_is_blocked(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        inst1 = db.query(User).filter(User.username == "instructor").one()
        inst2 = User(
            username="instructor_two",
            email="inst2@smartlearn.edu.vn",
            full_name="Giảng viên Hai",
            password_hash=hash_password("instructor234"),
            role="instructor",
            is_active=True,
        )
        db.add(inst2)
        db.flush()
        db.add(
            Course(
                code="OWNED-BY-1",
                title="Khóa học của GV 1",
                instructor_id=inst1.id,
                is_published=True,
            )
        )
        db.commit()
    finally:
        db.close()

    # GV 2 đăng nhập và cố gắng import JSON trùng mã OWNED-BY-1 -> bị chặn 403
    login2 = client.post(
        "/api/v1/auth/login",
        json={"username": "instructor_two", "password": "instructor234"},
    )
    assert login2.status_code == 200

    payload = json.dumps(
        {"code": "OWNED-BY-1", "title": "Bị GV 2 chiếm quyền", "topics": []}
    )
    res = client.post("/api/v1/instructor/import", json={"json_text": payload})
    assert res.status_code == 403

    # Admin vẫn được phép cập nhật
    client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    res_admin = client.post("/api/v1/instructor/import", json={"json_text": payload})
    assert res_admin.status_code == 200


def test_admin_pagination_and_setting_validation(client):
    client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})

    paged = client.get("/api/v1/admin/dashboard?page=1&page_size=2&role=student")
    assert paged.status_code == 200
    body = paged.json()
    assert body["pagination"]["page"] == 1
    assert body["pagination"]["page_size"] == 2
    assert all(u["role"] == "student" for u in body["users"])

    bad_setting = client.put(
        "/api/v1/admin/settings",
        json={"settings": {"theory_weight": "khong-phai-so"}},
    )
    assert bad_setting.status_code == 400


def test_validate_production_config_warns_when_smtp_missing(monkeypatch, caplog):
    monkeypatch.setattr(app_config, "DEBUG", False)
    monkeypatch.setattr(app_config, "SECRET_KEY", "a" * 48)
    monkeypatch.setattr(app_config, "MAIL_WEBHOOK_URL", "")
    monkeypatch.setattr(app_config, "BREVO_API_KEY", "")
    monkeypatch.setattr(app_config, "SMTP_HOST", "")
    with caplog.at_level("WARNING", logger="smartlearn"):
        app_config.validate_production_config()
    assert any("MAIL_WEBHOOK_URL" in rec.message or "SMTP_HOST" in rec.message for rec in caplog.records)


def test_send_password_reset_email_prefers_mail_webhook(monkeypatch):
    from app import hardening

    captured = {}

    class _FakeResp:
        status = 200

        def read(self):
            return b'{"ok": true}'

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def _fake_urlopen(req, timeout=15):
        captured["url"] = req.full_url
        captured["body"] = json.loads(req.data.decode("utf-8"))
        return _FakeResp()

    monkeypatch.setattr(app_config, "MAIL_WEBHOOK_URL", "https://script.google.com/macros/s/test/exec")
    monkeypatch.setattr(app_config, "MAIL_WEBHOOK_SECRET", "my-secret-123")
    monkeypatch.setattr(hardening.urllib.request, "urlopen", _fake_urlopen)

    ok = hardening.send_password_reset_email(
        "user@example.com",
        "Học Viên",
        "https://smartlearn.example/app/reset-password?token=abc",
    )
    assert ok is True
    assert captured["url"] == "https://script.google.com/macros/s/test/exec"
    assert captured["body"]["secret"] == "my-secret-123"
    assert captured["body"]["to"] == "user@example.com"


def test_send_password_reset_email_prefers_brevo_https_api(monkeypatch):
    from app import hardening

    captured = {}

    class _FakeResp:
        status = 201

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    def _fake_urlopen(req, timeout=12):
        captured["url"] = req.full_url
        captured["api_key"] = req.headers.get("Api-key")
        captured["body"] = json.loads(req.data.decode("utf-8"))
        return _FakeResp()

    monkeypatch.setattr(app_config, "BREVO_API_KEY", "xkeysib-test-only")
    monkeypatch.setattr(app_config, "SMTP_FROM", "CongManh0411@gmail.com")
    monkeypatch.setattr(hardening.urllib.request, "urlopen", _fake_urlopen)

    ok = hardening.send_password_reset_email(
        "user@example.com",
        "Học Viên",
        "https://smartlearn.example/app/reset-password?token=abc",
    )
    assert ok is True
    assert captured["url"] == "https://api.brevo.com/v3/smtp/email"
    assert captured["api_key"] == "xkeysib-test-only"
    assert captured["body"]["sender"]["email"] == "CongManh0411@gmail.com"
    assert captured["body"]["to"][0]["email"] == "user@example.com"


def test_rate_limiter_and_cache_fallback_gracefully_with_invalid_redis(monkeypatch):
    from app import hardening

    monkeypatch.setattr(app_config, "REDIS_URL", "redis://127.0.0.1:63999/0")
    monkeypatch.setattr(hardening, "_redis_client", None)
    monkeypatch.setattr(hardening, "_redis_client_url", None)

    allowed, retry_after = hardening.rate_limiter.check("fallback-test-key", limit=2, window_sec=60)
    assert allowed is True
    assert retry_after == 0

    hardening.analytics_cache.set(("k", 1), {"ok": True}, ttl_sec=10)
    assert hardening.analytics_cache.get(("k", 1)) == {"ok": True}
    hardening.analytics_cache.clear()
    hardening.rate_limiter.clear()
