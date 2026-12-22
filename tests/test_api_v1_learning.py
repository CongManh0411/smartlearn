import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import Course, User
from app.seed import seed_initial_data


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_api_v1_learning.db"
    test_engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()
    seed_initial_data(db, seed_curriculum=True)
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


def _api_login(client: TestClient, username: str, password: str):
    res = client.post("/api/v1/auth/login", json={"username": username, "password": password})
    assert res.status_code == 200
    return res.json()


def test_student_dashboard_enroll_roadmap_and_lesson_progress_flow(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        course_id = course.id
    finally:
        db.close()

    _api_login(client, "student", "student123")

    # 1. Dashboard ban đầu: khóa học xuất bản nằm trong catalog_courses
    dash0 = client.get("/api/v1/student/dashboard")
    assert dash0.status_code == 200
    d0 = dash0.json()
    assert len(d0["catalog_courses"]) >= 1
    assert any(c["id"] == course_id for c in d0["catalog_courses"])

    # 2. Ghi danh khóa học qua API v1
    enr = client.post(f"/api/v1/courses/{course_id}/enroll")
    assert enr.status_code == 200
    assert enr.json()["enrolled"] is True

    dash1 = client.get("/api/v1/student/dashboard")
    assert dash1.status_code == 200
    d1 = dash1.json()
    assert any(c["id"] == course_id for c in d1["enrolled_courses"])
    assert len(d1["analytics"]["topic_map"]) > 0

    # 3. Xem Roadmap khóa học (gồm DAG nodes/edges + danh sách chủ đề Topo + resume_lesson)
    rm = client.get(f"/api/v1/courses/{course_id}/roadmap")
    assert rm.status_code == 200
    rm_data = rm.json()
    assert rm_data["course"]["code"] == "PY-BASIC"
    assert rm_data["is_enrolled"] is True
    assert len(rm_data["topics"]) >= 4
    assert len(rm_data["dag"]["nodes"]) >= 4
    assert len(rm_data["dag"]["edges"]) >= 1
    first_lesson = rm_data["resume_lesson"]
    assert first_lesson is not None

    # 4. Đọc bài giảng và đánh dấu hoàn thành / hủy hoàn thành
    les = client.get(f"/api/v1/courses/{course_id}/lessons/{first_lesson['id']}")
    assert les.status_code == 200
    les_data = les.json()
    assert les_data["is_completed"] is False
    assert len(les_data["lesson"]["content_md"]) > 10
    assert len(les_data["outline"]) == len(rm_data["topics"])

    mark_done = client.post(
        f"/api/v1/courses/{course_id}/lessons/{first_lesson['id']}/progress",
        json={"completed": True},
    )
    assert mark_done.status_code == 200
    done_data = mark_done.json()
    assert done_data["is_completed"] is True
    assert done_data["topic_progress"]["done_count"] == 1
    assert done_data["course_progress"]["course_done_lessons"] == 1

    # Kiểm tra lại trạng thái bài giảng đã cập nhật
    les_after = client.get(f"/api/v1/courses/{course_id}/lessons/{first_lesson['id']}")
    assert les_after.json()["is_completed"] is True

    # Bỏ đánh dấu hoàn thành
    unmark = client.post(
        f"/api/v1/courses/{course_id}/lessons/{first_lesson['id']}/progress",
        json={"completed": False},
    )
    assert unmark.status_code == 200
    assert unmark.json()["is_completed"] is False
    assert unmark.json()["course_progress"]["course_done_lessons"] == 0


def test_student_blocked_from_draft_course_roadmap_while_instructor_can_preview(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        inst = db.query(User).filter(User.username == "instructor").one()
        draft = Course(
            code="DRAFT-V1",
            title="Khóa học bản nháp",
            instructor_id=inst.id,
            is_published=False,
        )
        db.add(draft)
        db.commit()
        draft_id = draft.id
    finally:
        db.close()

    _api_login(client, "student", "student123")
    stu_res = client.get(f"/api/v1/courses/{draft_id}/roadmap")
    assert stu_res.status_code == 403
    assert stu_res.json()["error"]["code"] == "FORBIDDEN"

    _api_login(client, "instructor", "instructor123")
    inst_res = client.get(f"/api/v1/courses/{draft_id}/roadmap")
    assert inst_res.status_code == 200
    assert inst_res.json()["course"]["code"] == "DRAFT-V1"
