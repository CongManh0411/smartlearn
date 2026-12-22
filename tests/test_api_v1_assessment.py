import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import CodingExercise, Course, Question, Topic
from app.seed import seed_initial_data


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_api_v1_assessment.db"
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


def _login_student(client: TestClient):
    res = client.post("/api/v1/auth/login", json={"username": "student", "password": "student123"})
    assert res.status_code == 200


def test_diagnostic_quiz_reassessment_smart_practice_notebook_and_leitner(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        q_answers = {
            q.id: q.correct_answer.split("||")[0].strip()
            for q in db.query(Question).all()
        }
        first_ex = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()
        course_id, t1_id, ex_id = course.id, t1.id, first_ex.id
    finally:
        db.close()

    _login_student(client)

    # 1. GET Diagnostic: đảm bảo không rò rỉ đáp án trước khi nộp bài
    diag_get = client.get(f"/api/v1/courses/{course_id}/diagnostic")
    assert diag_get.status_code == 200
    diag_data = diag_get.json()
    assert len(diag_data["questions"]) >= 8
    assert diag_data["questions"][0]["graded"] is None
    assert "correct_answer" not in diag_data["questions"][0]

    # Nộp Diagnostic với cố ý sai 2 câu đầu để sinh mục trong Sổ tay lỗi sai & Leitner
    selected_ids = diag_data["selected_question_ids"]
    diag_answers = {}
    for idx, qid in enumerate(selected_ids):
        diag_answers[str(qid)] = "__WRONG__" if idx < 2 else q_answers[qid]

    diag_post = client.post(
        f"/api/v1/courses/{course_id}/diagnostic",
        json={"answers": diag_answers, "selected_question_ids": selected_ids},
    )
    assert diag_post.status_code == 200
    dp = diag_post.json()
    assert dp["diagnostic_completed"] is True
    assert dp["quiz_result"]["total_items"] == len(selected_ids)
    assert dp["questions"][0]["graded"]["is_correct"] is False
    assert "correct_answer" in dp["questions"][0]["graded"]

    # 2. Mini-Check, Topic Quiz, Reassessment, Smart Practice
    mc_get = client.get(f"/api/v1/courses/{course_id}/topics/{t1_id}/mini-check")
    assert mc_get.status_code == 200
    mc_qids = mc_get.json()["selected_question_ids"]
    mc_post = client.post(
        f"/api/v1/courses/{course_id}/topics/{t1_id}/mini-check",
        json={"answers": {str(qid): q_answers[qid] for qid in mc_qids}, "selected_question_ids": mc_qids},
    )
    assert mc_post.status_code == 200
    assert mc_post.json()["quiz_result"]["score_percent"] == 100.0

    qz_get = client.get(f"/api/v1/courses/{course_id}/topics/{t1_id}/quiz")
    assert qz_get.status_code == 200
    qz_qids = qz_get.json()["selected_question_ids"]
    qz_post = client.post(
        f"/api/v1/courses/{course_id}/topics/{t1_id}/quiz",
        json={"answers": {str(qid): "__WRONG__" if i == 0 else q_answers[qid] for i, qid in enumerate(qz_qids)}},
    )
    assert qz_post.status_code == 200

    re_get = client.get(f"/api/v1/courses/{course_id}/topics/{t1_id}/reassessment")
    assert re_get.status_code == 200
    re_qids = re_get.json()["selected_question_ids"]
    re_post = client.post(
        f"/api/v1/courses/{course_id}/topics/{t1_id}/reassessment",
        json={"answers": {str(qid): q_answers[qid] for qid in re_qids}, "selected_question_ids": re_qids},
    )
    assert re_post.status_code == 200

    sp_get = client.get(f"/api/v1/courses/{course_id}/topics/{t1_id}/smart-practice?error_type=concept")
    assert sp_get.status_code == 200
    sp_qids = sp_get.json()["selected_question_ids"]
    sp_post = client.post(
        f"/api/v1/courses/{course_id}/topics/{t1_id}/smart-practice",
        json={
            "answers": {str(qid): q_answers[qid] for qid in sp_qids},
            "selected_question_ids": sp_qids,
            "target_error_type": "concept",
        },
    )
    assert sp_post.status_code == 200

    # 3. Sổ tay lỗi sai
    nb_res = client.get("/api/v1/student/error-notebook")
    assert nb_res.status_code == 200
    nb = nb_res.json()
    assert nb["summary"]["total_errors"] >= 1

    # 4. Leitner Review: ép một câu lỗi đến hạn hôm nay rồi kiểm tra nộp bài nâng hộp
    from datetime import timedelta
    from app.models import StudentItemState, utcnow

    db = SessionLocal()
    try:
        err_st = db.query(StudentItemState).filter(StudentItemState.fail_count > 0).first()
        err_st.next_review_at = utcnow() - timedelta(hours=1)
        due_qid = err_st.question_id
        db.commit()
    finally:
        db.close()

    lt_get = client.get("/api/v1/student/leitner-review")
    assert lt_get.status_code == 200
    lt_data = lt_get.json()
    assert due_qid in lt_data["selected_question_ids"]

    lt_post = client.post(
        "/api/v1/student/leitner-review",
        json={
            "answers": {str(qid): q_answers[qid] for qid in lt_data["selected_question_ids"]},
            "selected_question_ids": lt_data["selected_question_ids"],
        },
    )
    assert lt_post.status_code == 200
    assert lt_post.json()["review_result"]["promoted_count"] >= 1

    # 5. Coding Lab metadata: không lộ solution_code và test case ẩn
    coding_res = client.get(f"/api/v1/coding/{ex_id}")
    assert coding_res.status_code == 200
    c_json = coding_res.json()
    assert "solution_code" not in c_json["exercise"]
    assert c_json["total_cases"] >= len(c_json["sample_cases"])
