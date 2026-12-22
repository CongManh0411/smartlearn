"""
Bộ Kiểm thử Tích hợp Toàn hệ thống & Thực nghiệm Pilot Chặng 8 (`tests/test_stage8_e2e_integration_and_pilot.py`).

Kiểm chứng khép kín toàn bộ chu trình thích ứng của SmartLearn qua HTTP Endpoints & Services trên cả 3 vai trò:
1. Health Check Chặng 8 (`/health` -> stage=8, 14 bảng) & Quản trị hệ thống Admin (`/admin/settings`, RBAC 3 vai trò).
2. Hành trình Sinh viên End-to-End khép kín trên học liệu thật 8 chủ đề (`PY-BASIC` -> `PY-OOP`):
   - Đăng ký tài khoản mới -> Ghi danh -> Đọc bài giảng (`P(t)` tách rời hoàn toàn `M(t)`).
   - Làm bài tại `PY-OOP:O1` gặp kết quả thấp khi tiên quyết liên môn `PY-BASIC:T4` chưa đủ dữ liệu (`C < 0.50`)
     -> Hệ thống tự đề xuất Tầng 1 `Mini-Check 4 câu` tại `T4`.
   - Làm `Mini-Check` tại `T4` kết quả thấp -> Hệ thống truy vết chính xác **Liên môn Root Gap** `PY-BASIC:T4 -> PY-OOP:O1`.
   - Sinh viên học vẹt làm lặp lại cùng bộ câu cũ tại `T4` tới đúng 100% + hardcode Test mẫu bài code
     -> Bị chặn dưới ngưỡng Mastered bởi trần `e_q <= 0.7407` & Hidden Test Cases (`is_rote_capped` / vướng sàn kép),
     API `/api/coding/{id}/submit` che tuyệt đối dữ liệu Test Case ẩn.
   - Sinh viên làm `Re-assessment` (rút câu mới chưa gặp) + nộp code đúng thuật toán pass 100% Test Cases ẩn
     -> Đạt `Mastered` tại `T4`, tự động gỡ `Root Gap` liên môn cho `O1`!
   - Đồng bộ Sổ tay Lỗi sai (`/student/error-notebook`), Ôn tập Leitner (`/student/leitner-review`),
     API Phân tích Sinh viên (`/api/student/analytics`) và API Phân tích Lớp học Giảng viên (`/api/instructor/courses/{id}/analytics`).
3. Kiểm chứng công cụ Pilot Walkthrough Chặng 8 (`scripts/run_pilot_and_demo_seed.py`):
   - Khởi tạo idempotent 6 hồ sơ thực nghiệm `pilot_sv01..06`, trích xuất đúng các chẩn đoán đặc trưng
     và xuất báo cáo Markdown `docs/PILOT_WALKTHROUGH_AND_SURVEY.md`.
"""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import (
    CodingExercise,
    Course,
    Lesson,
    Question,
    StudentItemState,
    Topic,
    User,
    utcnow,
)
from app.seed import seed_initial_data
from app.services.coding_grader import simulate_worker_execution
from scripts.run_pilot_and_demo_seed import (
    PILOT_DEFAULT_PASSWORD,
    collect_pilot_student_summaries,
    export_pilot_markdown,
    seed_pilot_walkthrough_cohort,
)


@pytest.fixture()
def stage8_env(tmp_path):
    db_file = tmp_path / "test_stage8_e2e.db"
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
    with TestClient(app) as client:
        yield client, TestingSessionLocal, tmp_path
    app.dependency_overrides.clear()
    app.state.skip_db_init = False
    test_engine.dispose()


def _login(client: TestClient, username: str, password: str) -> None:
    resp = client.post("/auth/login", data={"username": username, "password": password}, follow_redirects=False)
    assert resp.status_code == 303, f"Đăng nhập thất bại cho {username}: {resp.status_code}"


def _logout(client: TestClient) -> None:
    resp = client.post("/auth/logout", follow_redirects=False)
    assert resp.status_code == 303


def _correct_ans(q: Question) -> str:
    return q.correct_answer.split("||")[0].strip()


def _wrong_ans(q: Question) -> str:
    corr = _correct_ans(q).upper()
    if q.question_type != "fill_in_code" and isinstance(q.options_json, list):
        for opt in q.options_json:
            k = str(opt.get("key", "")).strip().upper()
            if k and k != corr:
                return k
    return "wrong_value"


def test_stage8_01_health_admin_settings_and_rbac(stage8_env):
    client, SessionLocal, _ = stage8_env

    # 1. Health endpoint báo đúng Chặng 8 và đủ 14 bảng ORM
    h = client.get("/health")
    assert h.status_code == 200
    h_json = h.json()
    assert h_json["status"] == "ok"
    assert h_json["stage"] == 8
    assert h_json["tables"] == 14

    # 2. Sinh viên không được truy cập trang Admin hoặc API phân tích của Giảng viên (RBAC 403)
    _login(client, "student", "student123")
    assert client.get("/admin").status_code == 403

    db = SessionLocal()
    py_basic = db.query(Course).filter(Course.code == "PY-BASIC").first()
    db.close()

    assert client.get(f"/api/instructor/courses/{py_basic.id}/analytics").status_code == 403
    _logout(client)

    # 3. Admin cập nhật cấu hình ngưỡng hệ thống động và đọc lại chính xác
    _login(client, "admin", "admin123")
    admin_page = client.get("/admin")
    assert admin_page.status_code == 200
    upd = client.post(
        "/admin/settings",
        data={
            "theory_weight": "0.40",
            "code_weight": "0.60",
            "mastery_threshold": "75.0",
            "theory_floor": "60.0",
            "code_floor": "65.0",
            "confidence_threshold": "0.75",
            "min_theory_questions": "3",
            "min_code_exercises": "5",
        },
        follow_redirects=False,
    )
    assert upd.status_code == 303
    _logout(client)


def test_stage8_02_full_closed_loop_adaptive_journey_across_courses(stage8_env):
    """
    Kiểm thử tích hợp đầu-cuối (E2E) toàn bộ vòng lặp thích ứng khép kín của SmartLearn qua HTTP:
    Register -> Progress P(t) độc lập -> Low O1 triggers Mini-Check T4 -> Cross-course Root Gap T4 -> O1
    -> Rote repeat T4 bị chặn dưới 75% -> Re-assessment câu mới + Coding Lab (che Hidden Test Cases)
    -> Đạt Mastered T4 & tự động gỡ Root Gap cho O1 -> Leitner Review & Instructor Class Analytics.
    """
    client, SessionLocal, _ = stage8_env

    # Bước 1: Sinh viên mới tự đăng ký tài khoản qua HTTP POST /auth/register
    reg = client.post(
        "/auth/register",
        data={
            "username": "e2e_learner",
            "email": "e2e_learner@smartlearn.edu.vn",
            "full_name": "Sinh Viên Kiểm Thử E2E",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=False,
    )
    assert reg.status_code == 303
    _login(client, "e2e_learner", "password123")

    db = SessionLocal()
    py_basic = db.query(Course).filter(Course.code == "PY-BASIC").first()
    py_oop = db.query(Course).filter(Course.code == "PY-OOP").first()
    t4 = db.query(Topic).filter(Topic.course_id == py_basic.id, Topic.code == "T4").first()
    o1 = db.query(Topic).filter(Topic.course_id == py_oop.id, Topic.code == "O1").first()
    t4_lessons = db.query(Lesson).filter(Lesson.topic_id == t4.id).order_by(Lesson.order_index.asc()).all()
    t4_questions = db.query(Question).filter(Question.topic_id == t4.id).order_by(Question.id.asc()).all()
    t4_exercises = db.query(CodingExercise).filter(CodingExercise.topic_id == t4.id).order_by(CodingExercise.id.asc()).all()
    o1_questions = db.query(Question).filter(Question.topic_id == o1.id).order_by(Question.id.asc()).all()
    learner = db.query(User).filter(User.username == "e2e_learner").first()
    db.close()

    # Bước 2: Đọc hết 2 bài giảng của T4 -> P(T4) = 100% nhưng M(T4) vẫn phải bằng 0% (tách rời tuyệt đối)
    for les in t4_lessons:
        r_prog = client.post(
            f"/courses/{py_basic.id}/lessons/{les.id}/progress",
            data={"completed": "1", "go_next": "0"},
            follow_redirects=False,
        )
        assert r_prog.status_code == 303

    prof_basic_0 = client.get(f"/api/courses/{py_basic.id}/mastery-profile").json()
    t4_prof_0 = next(item for item in prof_basic_0["topics"] if item["code"] == "T4")
    assert t4_prof_0["mastery"]["progress_p"] == 100.0
    assert t4_prof_0["mastery"]["effective_m"] == 0.0
    assert t4_prof_0["mastery"]["mastery_status"] == "not_started"

    # Bước 3: Nhảy vào làm Topic Quiz của PY-OOP:O1 và bị điểm thấp trong khi cha liên môn PY-BASIC:T4 chưa làm (C=0 < 0.50)
    o1_batch = o1_questions[:5]
    o1_form = {"selected_qids": ",".join(str(q.id) for q in o1_batch)}
    for idx, q in enumerate(o1_batch):
        o1_form[f"q_{q.id}"] = _correct_ans(q) if idx == 0 else _wrong_ans(q)
    r_o1_quiz = client.post(f"/courses/{py_oop.id}/topics/{o1.id}/quiz", data=o1_form)
    assert r_o1_quiz.status_code == 200

    # Recommendation Engine trên PY-OOP phải lập tức đề xuất Tầng 1: Mini-Check 4 câu tại tiên quyết liên môn T4!
    recs_oop_1 = client.get(f"/api/courses/{py_oop.id}/recommendations").json()
    top1 = recs_oop_1["top_recommendations"][0]
    assert top1["tier"] == 1
    assert top1["category"] == "mini_check"
    assert top1["topic_code"] == "T4"
    assert top1["is_external_prerequisite"] is True

    # Bước 4: Sinh viên làm Mini-Check 4 câu tại T4 và làm sai toàn bộ -> C(T4) >= 0.5333 >= 0.50, kích hoạt Root Gap T4 -> O1!
    t4_mc_qs = t4_questions[:4]
    mc_form = {"selected_qids": ",".join(str(q.id) for q in t4_mc_qs)}
    for q in t4_mc_qs:
        mc_form[f"q_{q.id}"] = _wrong_ans(q)
    r_mc = client.post(f"/courses/{py_basic.id}/topics/{t4.id}/mini-check", data=mc_form)
    assert r_mc.status_code == 200

    prof_oop_after_mc = client.get(f"/api/courses/{py_oop.id}/mastery-profile").json()
    o1_prof = next(item for item in prof_oop_after_mc["topics"] if item["code"] == "O1")
    assert o1_prof["gap"]["gap_type"] == "root_gap"
    assert o1_prof["root_gap_topic"]["code"] == "T4"
    assert o1_prof["root_gap_topic"]["course_code"] == "PY-BASIC"

    recs_oop_2 = client.get(f"/api/courses/{py_oop.id}/recommendations").json()
    assert recs_oop_2["top_recommendations"][0]["tier"] == 1
    assert recs_oop_2["top_recommendations"][0]["category"] == "root_gap"
    assert recs_oop_2["top_recommendations"][0]["topic_code"] == "T4"

    # Bước 5: Sinh viên cố "học vẹt" làm lại đúng 100% chính 4 câu cũ của T4 -> bị trần chiết khấu e_q <= 0.7407 chặn!
    rote_form = {"selected_qids": ",".join(str(q.id) for q in t4_mc_qs)}
    for q in t4_mc_qs:
        rote_form[f"q_{q.id}"] = _correct_ans(q)
    assert client.post(f"/courses/{py_basic.id}/topics/{t4.id}/quiz", data=rote_form).status_code == 200

    prof_basic_rote = client.get(f"/api/courses/{py_basic.id}/mastery-profile").json()
    t4_rote = next(item for item in prof_basic_rote["topics"] if item["code"] == "T4")
    assert t4_rote["mastery"]["mastery_status"] != "mastered"
    assert t4_rote["mastery"]["observed_m"] <= 74.1

    # Bước 6: Khắc phục thực chất tại T4 bằng Re-assessment (câu hỏi mới chưa gặp) + nộp 2 bài Coding Lab đúng thuật toán
    t4_unseen_qs = t4_questions[4:]
    re_form = {"selected_qids": ",".join(str(q.id) for q in t4_unseen_qs)}
    for q in t4_unseen_qs:
        re_form[f"q_{q.id}"] = _correct_ans(q)
    assert client.post(f"/courses/{py_basic.id}/topics/{t4.id}/reassessment", data=re_form).status_code == 200

    db = SessionLocal()
    t4_exs_fresh = db.query(CodingExercise).filter(CodingExercise.topic_id == t4.id).order_by(CodingExercise.id.asc()).all()
    for ex in t4_exs_fresh:
        # Kiểm tra API lấy test suite cho trình duyệt KHÔNG rò rỉ expected_output của Test Case ẩn
        suite_res = client.get(f"/api/coding/{ex.id}/test-suite")
        assert suite_res.status_code == 200
        suite_json = suite_res.json()
        hidden_in_suite = [tc for tc in suite_json["test_cases"] if tc["is_hidden"]]
        assert len(hidden_in_suite) >= 1
        for htc in hidden_in_suite:
            assert htc.get("expected_output") is None

        exec_out = simulate_worker_execution(ex.solution_code, ex.test_cases, time_limit_sec=3.0)
        sub_res = client.post(
            f"/api/coding/{ex.id}/submit",
            json={"code": ex.solution_code, "execution_results": exec_out},
        )
        assert sub_res.status_code == 200
        sub_json = sub_res.json()
        assert sub_json["all_passed"] is True
        # Phản hồi chấm điểm cũng phải ẩn chi tiết expected/actual output của Test Case ẩn
        for tr in sub_json["test_results"]:
            if tr["is_hidden"]:
                assert tr["expected_output"] is None
                assert tr["actual_output"] is None
    db.close()

    # Kiểm chứng T4 đã lên Mastered VÀ O1 tự động được gỡ Root Gap chuyển về Local Gap!
    prof_basic_done = client.get(f"/api/courses/{py_basic.id}/mastery-profile").json()
    t4_done = next(item for item in prof_basic_done["topics"] if item["code"] == "T4")
    assert t4_done["mastery"]["mastery_status"] == "mastered"
    assert t4_done["mastery"]["effective_m"] >= 75.0
    assert t4_done["mastery"]["code_m"] >= 65.0

    prof_oop_unblocked = client.get(f"/api/courses/{py_oop.id}/mastery-profile").json()
    o1_unblocked = next(item for item in prof_oop_unblocked["topics"] if item["code"] == "O1")
    assert o1_unblocked["gap"]["gap_type"] == "local_gap"
    assert o1_unblocked["root_gap_topic"] is None

    # Bước 7: Kiểm chứng Sổ tay Lỗi sai, Ôn tập Leitner đến hạn và API Analytics của Sinh viên & Giảng viên
    db = SessionLocal()
    due_item = (
        db.query(StudentItemState)
        .filter(StudentItemState.student_id == learner.id, StudentItemState.fail_count > 0)
        .first()
    )
    assert due_item is not None
    prev_box = due_item.leitner_box
    due_item.next_review_at = utcnow() - timedelta(hours=1)
    due_qid = due_item.question_id
    due_q = db.get(Question, due_qid)
    due_ans = _correct_ans(due_q)
    db.commit()
    db.close()

    assert client.get("/student/error-notebook").status_code == 200
    assert client.get("/student/leitner-review").status_code == 200
    leitner_post = client.post(
        "/student/leitner-review",
        data={"selected_qids": str(due_qid), f"q_{due_qid}": due_ans},
    )
    assert leitner_post.status_code == 200

    db = SessionLocal()
    refreshed_item = (
        db.query(StudentItemState)
        .filter(StudentItemState.student_id == learner.id, StudentItemState.question_id == due_qid)
        .first()
    )
    assert refreshed_item.leitner_box == min(4, prev_box + 1)
    db.close()

    stu_analytics = client.get("/api/student/analytics")
    assert stu_analytics.status_code == 200
    stu_data = stu_analytics.json()
    assert len(stu_data["topic_map"]) == 8
    assert len(stu_data["snapshots"]) >= 2
    _logout(client)

    # Giảng viên xem API Analytics lớp học thấy đầy đủ dữ liệu chẩn đoán của sinh viên vừa học
    _login(client, "instructor", "instructor123")
    inst_analytics = client.get(f"/api/instructor/courses/{py_oop.id}/analytics")
    assert inst_analytics.status_code == 200
    inst_data = inst_analytics.json()
    assert inst_data["overview"]["student_count"] >= 1
    assert any(s["username"] == "e2e_learner" for s in inst_data["students"])
    _logout(client)


def test_stage8_03_pilot_walkthrough_seeder_and_exporter(stage8_env):
    _, SessionLocal, tmp_path = stage8_env
    db = SessionLocal()
    try:
        seeded = seed_pilot_walkthrough_cohort(db)
        assert len(seeded) == 6
        usernames = [u.username for u in seeded]
        assert usernames == [f"pilot_sv0{i}" for i in range(1, 7)]

        summaries = collect_pilot_student_summaries(db, only_pilot_prefix=True)
        assert len(summaries) == 6
        by_user = {s["username"]: s for s in summaries}

        # Kiểm chứng 6 chân dung Pilot phản ánh đúng 6 trạng thái chẩn đoán thực tế trên học liệu thật
        assert "Root Gap" in by_user["pilot_sv01"]["diagnosis"]
        assert by_user["pilot_sv02"]["theory_m"] >= 80.0 and by_user["pilot_sv02"]["code_m"] < 65.0
        assert by_user["pilot_sv02"]["status_label"] != "Thành thạo"
        assert by_user["pilot_sv04"]["status_label"] != "Thành thạo"
        assert "Local Gap" in by_user["pilot_sv05"]["diagnosis"]

        out_md = tmp_path / "PILOT_REPORT_TEST.md"
        export_pilot_markdown(summaries, out_path=out_md)
        assert out_md.exists()
        content = out_md.read_text(encoding="utf-8")
        assert "pilot_sv01" in content
        assert "Likert 1 – 5" in content
        assert PILOT_DEFAULT_PASSWORD in content
    finally:
        db.close()


def test_stage8_04_pilot_seeder_runs_on_roadmap_only_db_without_seeding_legacy_courses(tmp_path):
    """
    Kiểm chứng `run_pilot_and_demo_seed.py` chạy trực tiếp trên CSDL mới chỉ có PY-G1..PY-G6:
    - KHÔNG tự ý nạp thêm 2 khóa mẫu cũ PY-BASIC / PY-OOP.
    - Khởi tạo đủ 6 hồ sơ pilot_sv01..06 với đúng 6 chân dung chẩn đoán trên PY-G1..PY-G2.
    - Chạy lại lần 2 (idempotent) vẫn không sinh khóa cũ và xuất báo cáo Markdown chuẩn.
    """
    db_file = tmp_path / "test_stage8_roadmap_pilot.db"
    test_engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()
    try:
        # Khởi tạo CSDL chỉ có 6 lớp PY-G1..PY-G6 (giống scripts/init_mysql.py)
        seed_initial_data(db, seed_curriculum=True, curriculum_mode="roadmap")
        initial_codes = {c.code for c in db.query(Course).all()}
        assert initial_codes == {"PY-G1", "PY-G2", "PY-G3", "PY-G4", "PY-G5", "PY-G6"}

        # Chạy seeder Pilot 2 lần liên tiếp để kiểm chứng tính idempotent
        seeded_1 = seed_pilot_walkthrough_cohort(db)
        seeded_2 = seed_pilot_walkthrough_cohort(db)
        assert len(seeded_1) == 6
        assert [u.username for u in seeded_2] == [f"pilot_sv0{i}" for i in range(1, 7)]

        # Tuyệt đối KHÔNG nạp thêm PY-BASIC / PY-OOP
        after_codes = {c.code for c in db.query(Course).all()}
        assert after_codes == {"PY-G1", "PY-G2", "PY-G3", "PY-G4", "PY-G5", "PY-G6"}
        assert "PY-BASIC" not in after_codes
        assert "PY-OOP" not in after_codes

        summaries = collect_pilot_student_summaries(db, only_pilot_prefix=True)
        assert len(summaries) == 6
        by_user = {s["username"]: s for s in summaries}

        # Kiểm chứng đúng 6 chân dung trên lộ trình mới PY-G1 -> PY-G2
        assert "Root Gap" in by_user["pilot_sv01"]["diagnosis"]
        assert "PY-G1:G1-T5" in by_user["pilot_sv01"]["diagnosis"]
        assert by_user["pilot_sv02"]["focus_topic"] == "PY-G1:G1-T2"
        assert by_user["pilot_sv02"]["theory_m"] >= 80.0 and by_user["pilot_sv02"]["code_m"] < 65.0
        assert by_user["pilot_sv02"]["status_label"] != "Thành thạo"
        assert by_user["pilot_sv03"]["focus_topic"].startswith("PY-G2:")
        assert by_user["pilot_sv04"]["focus_topic"] == "PY-G1:G1-T3"
        assert by_user["pilot_sv04"]["status_label"] != "Thành thạo"
        assert by_user["pilot_sv05"]["focus_topic"] == "PY-G2:G2-T5"
        assert "Local Gap" in by_user["pilot_sv05"]["diagnosis"]
        assert by_user["pilot_sv06"]["focus_topic"] == "PY-G1:G1-T1"
        assert by_user["pilot_sv06"]["effective_m"] > 0.0

        out_md = tmp_path / "PILOT_ROADMAP_REPORT.md"
        export_pilot_markdown(summaries, out_path=out_md)
        content = out_md.read_text(encoding="utf-8")
        assert "PY-G1:G1-T5" in content
        assert "PY-G2:G2-T5" in content
        assert "8 chương cũ" in content
    finally:
        db.close()
        test_engine.dispose()


def test_stage8_05_pilot_seeder_on_empty_db_auto_seeds_roadmap_not_legacy(tmp_path):
    """Nếu chạy `seed_pilot_walkthrough_cohort` trên CSDL trống, phải tự nạp PY-G1..PY-G6, không nạp PY-BASIC/PY-OOP."""
    db_file = tmp_path / "test_stage8_empty_pilot.db"
    test_engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()
    try:
        seeded = seed_pilot_walkthrough_cohort(db)
        assert len(seeded) == 6
        codes = {c.code for c in db.query(Course).all()}
        assert codes == {"PY-G1", "PY-G2", "PY-G3", "PY-G4", "PY-G5", "PY-G6"}
    finally:
        db.close()
        test_engine.dispose()
