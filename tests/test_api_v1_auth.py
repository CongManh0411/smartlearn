import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.seed import seed_initial_data


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_api_v1_auth.db"
    test_engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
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

    app.state.skip_db_init = True
    app.dependency_overrides[get_db] = override_get_db
    yield test_engine, TestingSessionLocal
    app.dependency_overrides.clear()
    app.state.skip_db_init = False
    test_engine.dispose()


@pytest.fixture()
def client(test_db):
    with TestClient(app) as c:
        yield c


def _assert_unified_error(res, expected_status: int, expected_code: str):
    assert res.status_code == expected_status
    body = res.json()
    assert isinstance(body.get("detail"), str)
    assert "error" in body
    assert body["error"]["status"] == expected_status
    assert body["error"]["code"] == expected_code
    assert body["error"]["message"] == body["detail"]
    assert isinstance(body["error"]["fields"], list)
    return body


def test_unauthenticated_me_returns_unified_401_json(client):
    res = client.get("/api/v1/auth/me")
    body = _assert_unified_error(res, 401, "UNAUTHORIZED")
    assert "đăng nhập" in body["detail"].lower()


def test_login_by_username_and_email_and_logout_flow(client):
    # Đăng nhập bằng username
    res = client.post("/api/v1/auth/login", json={"username": "student", "password": "student123"})
    assert res.status_code == 200
    data = res.json()
    assert data["user"]["username"] == "student"
    assert data["user"]["role"] == "student"
    assert "password_hash" not in data["user"]

    # Cookie session duy trì qua /api/v1/auth/me
    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["username"] == "student"
    assert me.json()["role"] == "student"

    # Đăng xuất xóa session
    out = client.post("/api/v1/auth/logout")
    assert out.status_code == 200
    assert "đăng xuất" in out.json()["message"].lower()

    _assert_unified_error(client.get("/api/v1/auth/me"), 401, "UNAUTHORIZED")

    # Đăng nhập bằng email
    res_email = client.post(
        "/api/v1/auth/login",
        json={"username": "instructor@smartlearn.edu.vn", "password": "instructor123"},
    )
    assert res_email.status_code == 200
    assert res_email.json()["user"]["role"] == "instructor"


def test_login_invalid_credentials_and_locked_account(client, test_db):
    _, SessionLocal = test_db

    bad = client.post("/api/v1/auth/login", json={"username": "student", "password": "wrong-password"})
    _assert_unified_error(bad, 401, "UNAUTHORIZED")

    db = SessionLocal()
    try:
        stu = db.query(User).filter(User.username == "student").one()
        stu.is_active = False
        db.commit()
    finally:
        db.close()

    locked = client.post("/api/v1/auth/login", json={"username": "student", "password": "student123"})
    body = _assert_unified_error(locked, 403, "FORBIDDEN")
    assert "khóa" in body["detail"].lower()


def test_register_creates_student_session_and_rejects_duplicates_or_bad_inputs(client):
    # Mật khẩu xác nhận không khớp -> 400
    mismatch = client.post(
        "/api/v1/auth/register",
        json={
            "username": "sv_moi",
            "email": "sv_moi@edu.vn",
            "full_name": "Nguyễn Sinh Viên Mới",
            "password": "password123",
            "confirm_password": "password999",
        },
    )
    _assert_unified_error(mismatch, 400, "BAD_REQUEST")

    # Tên đăng nhập quá ngắn -> 400
    short_user = client.post(
        "/api/v1/auth/register",
        json={
            "username": "ab",
            "email": "sv_moi@edu.vn",
            "full_name": "Nguyễn Sinh Viên Mới",
            "password": "password123",
            "confirm_password": "password123",
        },
    )
    _assert_unified_error(short_user, 400, "BAD_REQUEST")

    # Đăng ký hợp lệ -> 201 + role luôn là student + có session ngay
    ok = client.post(
        "/api/v1/auth/register",
        json={
            "username": "  SV_Moi  ",
            "email": "  SV_Moi@Edu.VN ",
            "full_name": " Nguyễn Sinh Viên Mới ",
            "password": "password123",
            "confirm_password": "password123",
        },
    )
    assert ok.status_code == 201
    created = ok.json()["user"]
    assert created["username"] == "sv_moi"
    assert created["email"] == "sv_moi@edu.vn"
    assert created["role"] == "student"

    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["username"] == "sv_moi"

    # Trùng username/email -> 409
    dup = client.post(
        "/api/v1/auth/register",
        json={
            "username": "sv_moi",
            "email": "other@edu.vn",
            "full_name": "Trùng Tên",
            "password": "password123",
            "confirm_password": "password123",
        },
    )
    _assert_unified_error(dup, 409, "CONFLICT")


def test_api_404_and_422_return_unified_json_errors(client):
    not_found = client.get("/api/v1/non-existent-endpoint")
    _assert_unified_error(not_found, 404, "NOT_FOUND")

    invalid_payload = client.post("/api/v1/auth/login", json={"username": "student"})
    body = _assert_unified_error(invalid_payload, 422, "VALIDATION_ERROR")
    assert any(f["field"] == "password" for f in body["error"]["fields"])


def test_auth_config_respects_show_demo_accounts_flag(client, monkeypatch):
    from app import config as app_config

    monkeypatch.setattr(app_config, "SHOW_DEMO_ACCOUNTS", False)
    res_prod = client.get("/api/v1/auth/config")
    assert res_prod.status_code == 200
    assert res_prod.json() == {"show_demo_accounts": False}

    monkeypatch.setattr(app_config, "SHOW_DEMO_ACCOUNTS", True)
    res_dev = client.get("/api/v1/auth/config")
    assert res_dev.status_code == 200
    assert res_dev.json() == {"show_demo_accounts": True}
