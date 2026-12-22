import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import sessionmaker
from sqlalchemy.schema import CreateTable

from app.config import DATABASE_URL
from app.database import Base, get_db
from app.main import app
from app.models import SystemSetting, User
from app.security import hash_password, verify_password
from app.seed import seed_initial_data


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_smartlearn.db"
    test_engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()
    seed_initial_data(db)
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


EXPECTED_TABLES = {
    "users",
    "system_settings",
    "courses",
    "course_enrollments",
    "topics",
    "topic_prerequisites",
    "lessons",
    "student_lesson_progress",
    "questions",
    "coding_exercises",
    "coding_test_cases",
    "assessment_attempts",
    "student_item_states",
    "mastery_snapshots",
}


def test_default_config_uses_mysql():
    assert DATABASE_URL.startswith("mysql+pymysql://")


def test_mysql_ddl_compilation_for_all_14_tables():
    dialect = mysql.dialect()
    compiled_ddls = {
        table.name: str(CreateTable(table).compile(dialect=dialect))
        for table in Base.metadata.sorted_tables
    }
    assert set(compiled_ddls.keys()) == EXPECTED_TABLES
    assert "MEDIUMTEXT" in compiled_ddls["lessons"]
    assert "MEDIUMTEXT" in compiled_ddls["coding_exercises"]
    assert "ENGINE=InnoDB" in compiled_ddls["users"]


def test_schema_has_all_14_tables(test_db):
    test_engine, _ = test_db
    inspector = inspect(test_engine)
    actual_tables = set(inspector.get_table_names())
    assert actual_tables == EXPECTED_TABLES
    assert len(actual_tables) == 14


def test_bcrypt_password_hashing():
    raw = "SmartLearn@2026"
    hashed = hash_password(raw)
    assert hashed != raw
    assert hashed.startswith("$2b$")
    assert verify_password(raw, hashed) is True
    assert verify_password("wrong-password", hashed) is False


def test_health_and_landing_page(client):
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["tables"] == 14
    assert health.json()["dialect"] == "mysql"

    home = client.get("/")
    assert home.status_code == 200
    assert "SmartLearn" in home.text


def test_unauthenticated_redirects_to_login(client):
    for path in ("/admin", "/instructor", "/student"):
        res = client.get(path, follow_redirects=False)
        assert res.status_code == 303
        assert res.headers["location"] == "/auth/login"


def test_student_registration_and_rbac(client):
    res = client.post(
        "/auth/register",
        data={
            "full_name": "Lê Quốc Bảo",
            "username": "lequocbao",
            "email": "bao@sv.edu.vn",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=False,
    )
    assert res.status_code == 303
    assert res.headers["location"] == "/student"

    assert client.get("/student").status_code == 200
    assert client.get("/instructor").status_code == 403
    assert client.get("/admin").status_code == 403


def test_instructor_rbac(client):
    res = client.post(
        "/auth/login",
        data={"username": "instructor", "password": "instructor123"},
        follow_redirects=False,
    )
    assert res.status_code == 303
    assert res.headers["location"] == "/instructor"

    assert client.get("/instructor").status_code == 200
    assert client.get("/admin").status_code == 403
    assert client.get("/student").status_code == 403


def test_admin_can_manage_users_and_settings(client, test_db):
    _, SessionLocal = test_db
    login = client.post(
        "/auth/login",
        data={"username": "admin", "password": "admin123"},
        follow_redirects=False,
    )
    assert login.status_code == 303
    assert login.headers["location"] == "/admin"
    assert client.get("/admin").status_code == 200

    create = client.post(
        "/admin/users/create",
        data={
            "full_name": "ThS. Phạm Thị Lan",
            "username": "gv_lan",
            "email": "lan@smartlearn.edu.vn",
            "password": "secret123",
            "role": "instructor",
        },
        follow_redirects=False,
    )
    assert create.status_code == 303

    update = client.post(
        "/admin/settings",
        data={"theory_weight": "0.35", "code_weight": "0.65"},
        follow_redirects=False,
    )
    assert update.status_code == 303

    db = SessionLocal()
    try:
        created_user = db.query(User).filter(User.username == "gv_lan").first()
        assert created_user is not None
        assert created_user.role == "instructor"
        assert db.get(SystemSetting, "theory_weight").setting_value == "0.35"
        assert db.get(SystemSetting, "code_weight").setting_value == "0.65"

        lock_res = client.post(f"/admin/users/{created_user.id}/toggle-active", follow_redirects=False)
        assert lock_res.status_code == 303
    finally:
        db.close()

    client.post("/auth/logout", follow_redirects=False)
    locked_login = client.post(
        "/auth/login",
        data={"username": "gv_lan", "password": "secret123"},
        follow_redirects=False,
    )
    assert locked_login.status_code == 303
    assert locked_login.headers["location"] == "/auth/login"
