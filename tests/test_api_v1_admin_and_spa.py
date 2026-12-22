import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import FRONTEND_DIST_DIR, app
from app.models import SystemSetting
from app.seed import seed_initial_data


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_api_v1_admin.db"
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


def test_admin_api_v1_users_and_settings_and_self_protection(client, test_db):
    _, SessionLocal = test_db

    # Instructor bị chặn khỏi API admin
    client.post("/api/v1/auth/login", json={"username": "instructor", "password": "instructor123"})
    assert client.get("/api/v1/admin/dashboard").status_code == 403

    # Đăng nhập Admin
    login = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    assert login.status_code == 200
    admin_id = login.json()["user"]["id"]

    dash = client.get("/api/v1/admin/dashboard")
    assert dash.status_code == 200
    assert dash.json()["role_counts"]["admin"] >= 1
    assert len(dash.json()["settings"]) >= 8

    # Không cho phép tự khóa hoặc tự hạ quyền chính mình
    assert client.post(f"/api/v1/admin/users/{admin_id}/toggle-active").status_code == 400
    assert (
        client.put(f"/api/v1/admin/users/{admin_id}/role", json={"role": "student"}).status_code
        == 400
    )

    # Tạo tài khoản mới, đổi vai trò, khóa tài khoản
    created = client.post(
        "/api/v1/admin/users",
        json={
            "username": "gv_moi",
            "email": "gv_moi@smartlearn.edu.vn",
            "full_name": "TS. Trần Văn Mới",
            "password": "password123",
            "role": "student",
        },
    )
    assert created.status_code == 201
    new_uid = created.json()["user"]["id"]

    role_res = client.put(f"/api/v1/admin/users/{new_uid}/role", json={"role": "instructor"})
    assert role_res.status_code == 200
    assert role_res.json()["role"] == "instructor"

    lock_res = client.post(f"/api/v1/admin/users/{new_uid}/toggle-active")
    assert lock_res.status_code == 200
    assert lock_res.json()["is_active"] is False

    # Cập nhật tham số hệ thống
    set_res = client.put(
        "/api/v1/admin/settings",
        json={"settings": {"theory_weight": "0.35", "code_weight": "0.65"}},
    )
    assert set_res.status_code == 200
    assert set_res.json()["updated_count"] == 2

    db = SessionLocal()
    try:
        assert db.get(SystemSetting, "theory_weight").setting_value == "0.35"
        assert db.get(SystemSetting, "code_weight").setting_value == "0.65"
    finally:
        db.close()


def test_fastapi_serves_react_spa_alongside_legacy_jinja_routes(client):
    # Route Jinja truyền thống vẫn giữ nguyên
    home = client.get("/")
    assert home.status_code == 200
    assert "SmartLearn" in home.text

    # Nếu đã build frontend/dist thì /app và mọi deep-link /app/... trả về SPA index.html
    if (FRONTEND_DIST_DIR / "index.html").is_file():
        spa_root = client.get("/app")
        assert spa_root.status_code == 200
        assert '<div id="root"></div>' in spa_root.text

        spa_deep = client.get("/app/courses/1/lessons/2")
        assert spa_deep.status_code == 200
        assert '<div id="root"></div>' in spa_deep.text
