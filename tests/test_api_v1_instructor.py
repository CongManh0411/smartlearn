import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.seed import seed_initial_data


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_api_v1_instructor.db"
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


def test_instructor_crud_dag_cycle_guard_import_export_and_analytics(client):
    # Sinh viên không được gọi API giảng viên -> 403
    client.post("/api/v1/auth/login", json={"username": "student", "password": "student123"})
    assert client.get("/api/v1/instructor/dashboard").status_code == 403

    # Đăng nhập Giảng viên
    client.post("/api/v1/auth/login", json={"username": "instructor", "password": "instructor123"})

    # 1. Tạo khóa học
    c_res = client.post(
        "/api/v1/instructor/courses",
        json={"code": "py-web", "title": "Lập trình Web với Python", "description": "FastAPI", "is_published": True},
    )
    assert c_res.status_code == 201
    cid = c_res.json()["course"]["id"]
    assert c_res.json()["course"]["code"] == "PY-WEB"

    # 2. Tạo 2 chủ đề + cạnh tiên quyết + kiểm tra chặn chu trình DAG
    t1_res = client.post(
        f"/api/v1/instructor/courses/{cid}/topics",
        json={"code": "W1", "title": "HTTP cơ bản", "order_index": 1},
    )
    assert t1_res.status_code == 201
    t1_id = t1_res.json()["topic"]["id"]

    t2_res = client.post(
        f"/api/v1/instructor/courses/{cid}/topics",
        json={"code": "W2", "title": "Routing FastAPI", "order_index": 2, "prerequisite_ids": [t1_id]},
    )
    assert t2_res.status_code == 201
    t2_id = t2_res.json()["topic"]["id"]

    # Thử tạo chu trình ngược W2 -> W1 phải bị chặn 400
    cycle_res = client.post(
        f"/api/v1/instructor/courses/{cid}/prerequisites",
        json={"prerequisite_topic_id": t2_id, "topic_id": t1_id},
    )
    assert cycle_res.status_code == 400

    # 3. CRUD Bài giảng, Câu hỏi & Bài tập Code trên chủ đề W1
    les_res = client.post(
        f"/api/v1/instructor/topics/{t1_id}/lessons",
        json={"title": "Bài 1: Request & Response", "content_md": "# HTTP\nNội dung bài học", "order_index": 1, "estimated_minutes": 12},
    )
    assert les_res.status_code == 201
    les_id = les_res.json()["lesson_id"]

    q_res = client.post(
        f"/api/v1/instructor/topics/{t1_id}/questions",
        json={
            "question_type": "concept_mcq",
            "skill_dimension": "theory",
            "difficulty_weight": 1,
            "primary_error_type": "concept",
            "prompt_md": "Mã trạng thái HTTP tạo mới thành công là gì?",
            "options": [
                {"key": "A", "text": "201 Created"},
                {"key": "B", "text": "404 Not Found", "distractor_error_type": "concept"},
            ],
            "correct_answer": "A",
            "explanation_md": "201 biểu thị tài nguyên mới đã được khởi tạo.",
        },
    )
    assert q_res.status_code == 201
    q_id = q_res.json()["question_id"]

    ex_res = client.post(
        f"/api/v1/instructor/topics/{t1_id}/coding-exercises",
        json={
            "title": "Hàm nhân đôi",
            "problem_md": "Viết hàm `double(x)` trả về `x * 2`.",
            "starter_code": "def double(x):\n    pass\n",
            "difficulty_weight": 2,
            "primary_error_type": "logic",
            "time_limit_sec": 3,
            "test_cases": [
                {"input_data": "print(double(5))", "expected_output": "10", "description": "Mẫu", "is_hidden": False},
                {"input_data": "print(double(0))", "expected_output": "0", "description": "Biên", "is_hidden": True},
            ],
        },
    )
    assert ex_res.status_code == 201
    ex_id = ex_res.json()["exercise_id"]

    # Cập nhật + kiểm tra Topic Detail
    assert client.put(
        f"/api/v1/instructor/lessons/{les_id}",
        json={"title": "Bài 1 (Cập nhật)", "content_md": "# HTTP Updated", "order_index": 1, "estimated_minutes": 15},
    ).status_code == 200

    td = client.get(f"/api/v1/instructor/topics/{t1_id}")
    assert td.status_code == 200
    assert len(td.json()["lessons"]) == 1
    assert len(td.json()["questions"]) == 1
    assert len(td.json()["exercises"]) == 1

    # 4. Export JSON & Import JSON + Analytics
    exp = client.get(f"/api/v1/instructor/courses/{cid}/export")
    assert exp.status_code == 200
    exported_dict = exp.json()["curriculum"]
    exported_dict["code"] = "PY-WEB-CLONE"
    exported_dict["title"] = "Bản sao Lập trình Web"

    imp = client.post(
        "/api/v1/instructor/import",
        json={"json_text": json.dumps(exported_dict, ensure_ascii=False)},
    )
    assert imp.status_code == 200
    assert imp.json()["stats"]["courses_created"] == 1

    ana = client.get(f"/api/v1/instructor/courses/{cid}/analytics")
    assert ana.status_code == 200
    assert ana.json()["analytics"]["course"]["code"] == "PY-WEB"

    # 5. Xóa học liệu
    assert client.delete(f"/api/v1/instructor/questions/{q_id}").status_code == 200
    assert client.delete(f"/api/v1/instructor/coding-exercises/{ex_id}").status_code == 200
    assert client.delete(f"/api/v1/instructor/lessons/{les_id}").status_code == 200
    assert client.delete(f"/api/v1/instructor/courses/{cid}").status_code == 200
