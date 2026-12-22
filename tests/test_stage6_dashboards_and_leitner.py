"""
Bộ Kiểm thử Tự động Chặng 6 (18 Test Cases):
- Lặp lại ngắt quãng Leitner 4 hộp cố định (1 – 3 – 7 – 14 ngày): chuyển hộp 1 -> 2 -> 3 -> 4, chạm trần Hộp 4,
  rơi về Hộp 1 (+1 ngày) và đặt e_q = 0 khi trả lời sai (đồng bộ cả `quiz_grader.py` & `coding_grader.py`).
- Sổ tay Lỗi sai (`/student/error-notebook`) thống kê 4 hộp, lọc đến hạn hôm nay (`next_review_at <= now`)
  và phiên Ôn tập Leitner đến hạn (`GET/POST /student/leitner-review`).
- Dashboard Sinh viên & API `GET /api/student/analytics`: Bản đồ cây chủ đề 3 màu (+ Xám), song song `M_th` & `M_code`,
  dữ liệu timeline từ `mastery_snapshots`, phân bố 5 nhóm lỗi sai và nhắc lịch Leitner.
- Dashboard Giảng viên Chẩn đoán Lớp học & API `GET /api/instructor/courses/{course_id}/analytics`:
  tính đúng trung bình `P(t)`, tỷ lệ Diagnostic Test, Grouped Bar `M_th` vs `M_code`, cảnh báo chủ đề `Root Gap`
  kèm số SV bị chặn, phân bố 5 nhóm lỗi cả lớp, bảng tổng hợp sinh viên, an toàn khi lớp 0 SV, và RBAC 403.
"""

import json
import re
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import (
    CodingExercise,
    Course,
    CourseEnrollment,
    ERROR_TYPES,
    Lesson,
    MasterySnapshot,
    Question,
    StudentItemState,
    StudentLessonProgress,
    Topic,
    User,
    utcnow,
)
from app.security import hash_password
from app.seed import seed_initial_data
from app.services.analytics_service import (
    get_instructor_course_analytics,
    get_student_analytics,
    resolve_topic_map_color,
)
from app.services.coding_grader import grade_coding_submission, simulate_worker_execution
from app.services.leitner_service import (
    LEITNER_INTERVAL_DAYS,
    compute_leitner_transition,
    is_leitner_due,
)
from app.services.practice_service import get_student_error_notebook
from app.services.quiz_grader import submit_quiz_attempt


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_stage6.db"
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


def _login(client: TestClient, username: str, password: str):
    res = client.post(
        "/auth/login",
        data={"username": username, "password": password},
        follow_redirects=False,
    )
    assert res.status_code == 303


def _first_wrong_answer(q: Question) -> str:
    corr = q.correct_answer.split("||")[0].strip().upper()
    if q.question_type != "fill_in_code" and q.options_json:
        for cand in ("D", "C", "B", "A"):
            if cand != corr:
                return cand
    return "__WRONG_ANSWER__"


def _canonical_correct_answer(q: Question) -> str:
    return q.correct_answer.split("||")[0].strip()


# ---------------------------------------------------------------------------
# 1. KIỂM THỬ MÔ HÌNH LEITNER 4 HỘP (1 - 3 - 7 - 14 NGÀY) & ĐỒNG BỘ GRADERS
# ---------------------------------------------------------------------------
def test_01_leitner_math_schedule_1_3_7_14_and_ceiling_at_box4():
    """Kiểm chứng lịch cố định 1-3-7-14 ngày, tăng hộp 1->2->3->4 (trần 4) và rơi về Hộp 1 khi sai."""
    assert LEITNER_INTERVAL_DAYS == {1: 1, 2: 3, 3: 7, 4: 14}
    t0 = datetime(2026, 12, 20, 8, 0, 0)

    # Làm đúng ngay lần đầu (fail_count = 0) -> không vào Sổ tay lỗi sai, next_review_at = None
    box_clean, due_clean = compute_leitner_transition(1, is_correct=True, fail_count=0, is_new_state=True, now=t0)
    assert box_clean == 1
    assert due_clean is None

    # Làm sai lần đầu -> Hộp 1, hẹn ôn sau đúng 1 ngày
    b1, d1 = compute_leitner_transition(1, is_correct=False, fail_count=1, is_new_state=True, now=t0)
    assert b1 == 1
    assert d1 == t0 + timedelta(days=1)

    # Ôn tập đúng lần 1 (Hộp 1 -> Hộp 2: +3 ngày)
    b2, d2 = compute_leitner_transition(b1, is_correct=True, fail_count=1, is_new_state=False, now=t0)
    assert b2 == 2
    assert d2 == t0 + timedelta(days=3)

    # Ôn tập đúng lần 2 (Hộp 2 -> Hộp 3: +7 ngày)
    b3, d3 = compute_leitner_transition(b2, is_correct=True, fail_count=1, is_new_state=False, now=t0)
    assert b3 == 3
    assert d3 == t0 + timedelta(days=7)

    # Ôn tập đúng lần 3 (Hộp 3 -> Hộp 4: +14 ngày)
    b4, d4 = compute_leitner_transition(b3, is_correct=True, fail_count=1, is_new_state=False, now=t0)
    assert b4 == 4
    assert d4 == t0 + timedelta(days=14)

    # Ôn tập đúng tiếp ở Hộp 4 -> giữ nguyên trần Hộp 4 (+14 ngày)
    b4_cap, d4_cap = compute_leitner_transition(b4, is_correct=True, fail_count=1, is_new_state=False, now=t0)
    assert b4_cap == 4
    assert d4_cap == t0 + timedelta(days=14)

    # Đang ở Hộp 4 mà trả lời sai -> rơi thẳng về Hộp 1 (+1 ngày)
    b_drop, d_drop = compute_leitner_transition(b4_cap, is_correct=False, fail_count=2, is_new_state=False, now=t0)
    assert b_drop == 1
    assert d_drop == t0 + timedelta(days=1)


def test_02_quiz_grader_leitner_progression_and_reset_eq_zero(test_db):
    """Đồng bộ `quiz_grader.py`: sai -> Hộp 1 (+1d, e_q=0), đúng tăng dần 2->3->4, sai lại rơi về Hộp 1 & e_q=0."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        q = db.query(Question).filter(Question.topic_id == t1.id).order_by(Question.id.asc()).first()

        # Lần 1: Sai -> Hộp 1, next_review_at ~ now + 1 ngày, e_q = 0.0
        before = utcnow()
        submit_quiz_attempt(db, student.id, course.id, [q], {q.id: _first_wrong_answer(q)}, topic_id=t1.id)
        st = db.query(StudentItemState).filter_by(student_id=student.id, question_id=q.id).one()
        assert st.leitner_box == 1
        assert st.effective_evidence == 0.0
        assert st.next_review_at is not None
        delta_1 = (st.next_review_at - before).total_seconds() / 86400.0
        assert 0.98 <= delta_1 <= 1.05

        # Lần 2, 3, 4: Trả lời đúng liên tiếp -> Hộp 2 (3d) -> Hộp 3 (7d) -> Hộp 4 (14d)
        for expected_box, expected_days in ((2, 3), (3, 7), (4, 14)):
            ref = utcnow()
            submit_quiz_attempt(db, student.id, course.id, [q], {q.id: _canonical_correct_answer(q)}, topic_id=t1.id)
            db.refresh(st)
            assert st.leitner_box == expected_box
            assert st.effective_evidence == 0.7407
            days_diff = (st.next_review_at - ref).total_seconds() / 86400.0
            assert expected_days - 0.05 <= days_diff <= expected_days + 0.05

        # Lần 5: Đang ở Hộp 4 nhưng trả lời SAI -> rơi ngay về Hộp 1 (+1 ngày) và e_q = 0.0
        ref_drop = utcnow()
        submit_quiz_attempt(db, student.id, course.id, [q], {q.id: _first_wrong_answer(q)}, topic_id=t1.id)
        db.refresh(st)
        assert st.leitner_box == 1
        assert st.effective_evidence == 0.0
        assert st.fail_count == 2
        drop_days = (st.next_review_at - ref_drop).total_seconds() / 86400.0
        assert 0.98 <= drop_days <= 1.05
    finally:
        db.close()


def test_03_coding_grader_leitner_progression_and_reset_on_failure(test_db):
    """Đồng bộ `coding_grader.py`: nộp code sai -> Hộp 1 (+1d), sửa đúng tăng 2->3->4, sai lại rơi về Hộp 1 (+1d)."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        ex = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()

        bad_code = "def broken():\n    raise ValueError('fail')\n"
        bad_exec = simulate_worker_execution(bad_code, ex.test_cases)
        ok_exec = simulate_worker_execution(ex.solution_code, ex.test_cases)

        # Lần 1: Nộp sai -> Hộp 1 (+1 ngày), e_p = 0.0
        t_start = utcnow()
        res_fail = grade_coding_submission(db, student.id, course.id, ex, bad_code, bad_exec)
        assert res_fail["all_passed"] is False
        assert res_fail["leitner_box"] == 1
        st = db.query(StudentItemState).filter_by(student_id=student.id, exercise_id=ex.id).one()
        assert st.leitner_box == 1
        assert st.effective_evidence == 0.0
        assert 0.98 <= ((st.next_review_at - t_start).total_seconds() / 86400.0) <= 1.05

        # Lần 2, 3, 4: Nộp đúng -> Hộp 2 (3d) -> Hộp 3 (7d) -> Hộp 4 (14d)
        for exp_box, exp_days in ((2, 3), (3, 7), (4, 14)):
            ref = utcnow()
            res_ok = grade_coding_submission(db, student.id, course.id, ex, ex.solution_code, ok_exec)
            assert res_ok["all_passed"] is True
            assert res_ok["leitner_box"] == exp_box
            db.refresh(st)
            assert st.leitner_box == exp_box
            assert (exp_days - 0.05) <= ((st.next_review_at - ref).total_seconds() / 86400.0) <= (exp_days + 0.05)

        # Lần 5: Nộp sai lại từ Hộp 4 -> đưa thẳng về Hộp 1 (+1 ngày)
        ref_fail2 = utcnow()
        res_fail2 = grade_coding_submission(db, student.id, course.id, ex, bad_code, bad_exec)
        assert res_fail2["leitner_box"] == 1
        db.refresh(st)
        assert st.leitner_box == 1
        assert 0.98 <= ((st.next_review_at - ref_fail2).total_seconds() / 86400.0) <= 1.05
    finally:
        db.close()


def test_04_error_notebook_4box_stats_and_due_today_filter(test_db):
    """Sổ tay Lỗi sai thống kê đúng 4 hộp (Hộp 1..4) và lọc chính xác mục đến hạn hôm nay (`next_review_at <= now`)."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        qs = db.query(Question).filter(Question.topic_id == t1.id).order_by(Question.id.asc()).all()

        # Tạo 3 câu từng sai ở các hộp khác nhau & thời điểm hẹn ôn khác nhau
        submit_quiz_attempt(
            db,
            student.id,
            course.id,
            qs[:3],
            {q.id: _first_wrong_answer(q) for q in qs[:3]},
            topic_id=t1.id,
        )
        now = utcnow()
        st0 = db.query(StudentItemState).filter_by(student_id=student.id, question_id=qs[0].id).one()
        st1 = db.query(StudentItemState).filter_by(student_id=student.id, question_id=qs[1].id).one()
        st2 = db.query(StudentItemState).filter_by(student_id=student.id, question_id=qs[2].id).one()

        # st0: Hộp 1, đã quá hạn 2 giờ -> DUE
        st0.leitner_box = 1
        st0.next_review_at = now - timedelta(hours=2)

        # st1: Hộp 2, đã sửa đúng lần trước và vừa đến hạn (now - 5 phút) -> DUE
        st1.last_is_correct = True
        st1.leitner_box = 2
        st1.next_review_at = now - timedelta(minutes=5)

        # st2: Hộp 3, đã sửa đúng nhưng hẹn 5 ngày nữa -> NOT DUE
        st2.last_is_correct = True
        st2.leitner_box = 3
        st2.next_review_at = now + timedelta(days=5)
        db.commit()

        assert is_leitner_due(st0, now=now) is True
        assert is_leitner_due(st1, now=now) is True
        assert is_leitner_due(st2, now=now) is False

        nb_all = get_student_error_notebook(db, student_id=student.id, now=now)
        assert nb_all["summary"]["total_errors"] == 3
        assert nb_all["summary"]["all_box_counts"] == {1: 1, 2: 1, 3: 1, 4: 0}
        assert nb_all["summary"]["all_due_count"] == 2

        # Lọc chỉ các mục đến hạn ôn hôm nay (`due_only=True`)
        nb_due = get_student_error_notebook(db, student_id=student.id, due_only=True, now=now)
        assert nb_due["summary"]["total_errors"] == 2
        due_qids = {e["question_id"] for e in nb_due["entries"]}
        assert due_qids == {qs[0].id, qs[1].id}

        # Lọc riêng Hộp 3
        nb_box3 = get_student_error_notebook(db, student_id=student.id, leitner_box=3, now=now)
        assert nb_box3["summary"]["total_errors"] == 1
        assert nb_box3["entries"][0]["question_id"] == qs[2].id
    finally:
        db.close()


def test_05_leitner_review_session_get_and_post_e2e(client, test_db):
    """E2E `GET/POST /student/leitner-review`: chỉ rút câu đến hạn, chấm xong tăng hộp câu đúng & reset câu sai."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        qs = db.query(Question).filter(Question.topic_id == t1.id).order_by(Question.id.asc()).all()
        q_promote, q_reset, q_future = qs[0], qs[1], qs[2]

        submit_quiz_attempt(
            db,
            student.id,
            course.id,
            [q_promote, q_reset, q_future],
            {
                q_promote.id: _first_wrong_answer(q_promote),
                q_reset.id: _first_wrong_answer(q_reset),
                q_future.id: _first_wrong_answer(q_future),
            },
            topic_id=t1.id,
        )
        now = utcnow()
        st_promote = db.query(StudentItemState).filter_by(student_id=student.id, question_id=q_promote.id).one()
        st_promote.leitner_box = 2
        st_promote.last_is_correct = True
        st_promote.next_review_at = now - timedelta(hours=1)

        st_reset = db.query(StudentItemState).filter_by(student_id=student.id, question_id=q_reset.id).one()
        st_reset.leitner_box = 3
        st_reset.last_is_correct = True
        st_reset.next_review_at = now - timedelta(minutes=10)

        st_future = db.query(StudentItemState).filter_by(student_id=student.id, question_id=q_future.id).one()
        st_future.leitner_box = 2
        st_future.last_is_correct = True
        st_future.next_review_at = now + timedelta(days=2)
        db.commit()

        q_promote_id, q_reset_id, q_future_id = q_promote.id, q_reset.id, q_future.id
        ans_promote_ok = _canonical_correct_answer(q_promote)
        ans_reset_wrong = _first_wrong_answer(q_reset)
    finally:
        db.close()

    _login(client, "student", "student123")

    # 1. Trang Sổ tay lỗi sai lọc `due_only=1` hiển thị đúng 2 câu đến hạn
    nb_res = client.get("/student/error-notebook?due_only=1")
    assert nb_res.status_code == 200
    assert "Đến hạn ôn hôm nay" in nb_res.text

    # 2. GET /student/leitner-review chỉ nạp 2 câu đã đến hạn (không nạp q_future)
    rev_get = client.get("/student/leitner-review")
    assert rev_get.status_code == 200
    assert f'name="q_{q_promote_id}"' in rev_get.text
    assert f'name="q_{q_reset_id}"' in rev_get.text
    assert f'name="q_{q_future_id}"' not in rev_get.text

    # 3. POST /student/leitner-review: trả lời đúng q_promote (Hộp 2 -> 3) và trả lời sai q_reset (Hộp 3 -> 1)
    rev_post = client.post(
        "/student/leitner-review",
        data={
            "selected_qids": f"{q_promote_id},{q_reset_id}",
            f"q_{q_promote_id}": ans_promote_ok,
            f"q_{q_reset_id}": ans_reset_wrong,
        },
    )
    assert rev_post.status_code == 200
    assert "Hộp 2 → Hộp 3" in rev_post.text
    assert "Đưa về Hộp 1" in rev_post.text

    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        st_p = db.query(StudentItemState).filter_by(student_id=student.id, question_id=q_promote_id).one()
        st_r = db.query(StudentItemState).filter_by(student_id=student.id, question_id=q_reset_id).one()
        assert st_p.leitner_box == 3
        assert st_p.next_review_at > utcnow() + timedelta(days=6, hours=22)
        assert st_r.leitner_box == 1
        assert st_r.effective_evidence == 0.0
        assert st_r.next_review_at <= utcnow() + timedelta(days=1, minutes=5)
    finally:
        db.close()


def test_06_leitner_review_empty_due_state_renders_cleanly(client):
    """Khi sinh viên chưa có mục nào đến hạn, `GET /student/leitner-review` vẫn hiển thị sạch sẽ (HTTP 200)."""
    _login(client, "student", "student123")
    res = client.get("/student/leitner-review")
    assert res.status_code == 200
    assert "Không có mục nào đến hạn ôn tập Leitner hôm nay" in res.text


# ---------------------------------------------------------------------------
# 2. KIỂM THỬ DASHBOARD SINH VIÊN, BẢN ĐỒ 3 MÀU & API `/api/student/analytics`
# ---------------------------------------------------------------------------
def test_07_student_analytics_topic_map_3colors_and_gray(test_db):
    """Bản đồ chủ đề phân loại chuẩn 4 trạng thái màu: Xanh lá (Mastered), Vàng (Đang tiến bộ), Đỏ (Gap/Weak), Xám (Chưa kiểm tra)."""
    assert resolve_topic_map_color("not_started", "none") == "gray"
    assert resolve_topic_map_color("mastered", "none") == "green"
    assert resolve_topic_map_color("weak", "local_gap") == "red"
    assert resolve_topic_map_color("in_progress", "root_gap") == "red"
    assert resolve_topic_map_color("in_progress", "skill_imbalance") == "yellow"
    assert resolve_topic_map_color("in_progress", "none") == "yellow"

    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        db.add(CourseEnrollment(student_id=student.id, course_id=course.id, diagnostic_completed=True))
        db.commit()

        topics = {
            t.code: t
            for t in db.query(Topic).filter(Topic.course_id == course.id).all()
        }
        # T1: Làm sai toàn bộ -> Đỏ (Cần củng cố / Local Gap)
        t1_qs = db.query(Question).filter(Question.topic_id == topics["T1"].id).all()
        submit_quiz_attempt(
            db,
            student.id,
            course.id,
            t1_qs,
            {q.id: _first_wrong_answer(q) for q in t1_qs},
            topic_id=topics["T1"].id,
        )

        # T2: Mới làm đúng 2 câu lý thuyết (chưa đủ C >= 0.75 nhưng điểm quan sát tốt) -> Vàng (Đang tiến bộ)
        t2_th_qs = [
            q for q in db.query(Question).filter(Question.topic_id == topics["T2"].id).order_by(Question.id.asc()).all()
            if q.skill_dimension == "theory"
        ][:2]
        submit_quiz_attempt(
            db,
            student.id,
            course.id,
            t2_th_qs,
            {q.id: _canonical_correct_answer(q) for q in t2_th_qs},
            topic_id=topics["T2"].id,
        )

        analytics = get_student_analytics(db, student_id=student.id, course_id=course.id)
        by_code = {item["topic_code"]: item for item in analytics["topic_map"]}
        assert by_code["T1"]["color"] == "red"
        assert by_code["T2"]["color"] == "yellow"
        assert by_code["T2"]["theory_m"] == 100.0
        assert by_code["T3"]["color"] == "gray"
        assert by_code["T4"]["color"] == "gray"
    finally:
        db.close()


def test_08_student_analytics_timeline_from_mastery_snapshots_and_course_filter(client, test_db):
    """API `GET /api/student/analytics` trả về chuỗi timeline tiến bộ từ `mastery_snapshots` và hỗ trợ lọc `course_id`."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        py_basic = db.query(Course).filter(Course.code == "PY-BASIC").one()
        py_oop = db.query(Course).filter(Course.code == "PY-OOP").one()
        t1 = db.query(Topic).filter(Topic.course_id == py_basic.id, Topic.code == "T1").one()
        o1 = db.query(Topic).filter(Topic.course_id == py_oop.id, Topic.code == "O1").one()

        t1_qs = db.query(Question).filter(Question.topic_id == t1.id).order_by(Question.id.asc()).all()
        ex1 = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()
        o1_q = db.query(Question).filter(Question.topic_id == o1.id).first()

        # Lần 1 trên PY-BASIC: làm đúng 2/4 câu T1
        answers_1 = {
            q.id: (_canonical_correct_answer(q) if idx < 2 else _first_wrong_answer(q))
            for idx, q in enumerate(t1_qs)
        }
        submit_quiz_attempt(db, student.id, py_basic.id, t1_qs, answers_1, topic_id=t1.id)

        # Lần 2 trên PY-BASIC: nộp đúng bài Coding Lab T1 -> M_code và M(t) tăng lên
        ok_exec = simulate_worker_execution(ex1.solution_code, ex1.test_cases)
        grade_coding_submission(db, student.id, py_basic.id, ex1, ex1.solution_code, ok_exec)

        # Lần 3 trên PY-OOP: làm 1 câu O1
        submit_quiz_attempt(db, student.id, py_oop.id, [o1_q], {o1_q.id: _canonical_correct_answer(o1_q)}, topic_id=o1.id)

        basic_id, oop_id = py_basic.id, py_oop.id
    finally:
        db.close()

    _login(client, "student", "student123")

    # Toàn bộ khóa học: có đủ 3 mốc timeline
    res_all = client.get("/api/student/analytics")
    assert res_all.status_code == 200
    data_all = res_all.json()
    assert len(data_all["timeline"]) == 3
    assert len(data_all["chart_timeline"]["labels"]) == 3
    assert len(data_all["chart_timeline"]["effective_m"]) == 3

    # Lọc riêng PY-BASIC: đúng 2 mốc timeline và M(t) ở mốc 2 > mốc 1
    res_basic = client.get(f"/api/student/analytics?course_id={basic_id}")
    assert res_basic.status_code == 200
    data_basic = res_basic.json()
    assert data_basic["course_filter_id"] == basic_id
    assert len(data_basic["timeline"]) == 2
    assert data_basic["chart_timeline"]["effective_m"][1] > data_basic["chart_timeline"]["effective_m"][0]
    assert all(node["course_id"] == basic_id for node in data_basic["topic_map"])

    # Lọc riêng PY-OOP: đúng 1 mốc timeline
    res_oop = client.get(f"/api/student/analytics?course_id={oop_id}")
    assert res_oop.status_code == 200
    assert len(res_oop.json()["timeline"]) == 1


def test_09_student_analytics_5_error_distribution_and_leitner_due_counter(client, test_db):
    """API `/api/student/analytics` tổng hợp chính xác phân bố 5 nhóm lỗi sai và số mục Leitner đến hạn."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        qs = db.query(Question).filter(Question.topic_id == t1.id).order_by(Question.id.asc()).all()

        submit_quiz_attempt(
            db,
            student.id,
            course.id,
            qs[:2],
            {q.id: _first_wrong_answer(q) for q in qs[:2]},
            topic_id=t1.id,
        )
        # Đặt 1 mục đã đến hạn ôn hôm nay, 1 mục hẹn ngày mai
        states = db.query(StudentItemState).filter(StudentItemState.student_id == student.id).all()
        states[0].next_review_at = utcnow() - timedelta(minutes=30)
        states[1].next_review_at = utcnow() + timedelta(days=1)
        db.commit()
    finally:
        db.close()

    _login(client, "student", "student123")
    res = client.get("/api/student/analytics")
    assert res.status_code == 200
    payload = res.json()
    assert payload["error_distribution"]["keys"] == list(ERROR_TYPES)
    assert payload["error_distribution"]["total_error_items"] == 2
    assert payload["error_distribution"]["dominant_error_type"] in ERROR_TYPES
    assert payload["leitner"]["total_items"] == 2
    assert payload["leitner"]["due_today_count"] == 1


def test_10_student_dashboard_html_chartjs_and_3color_map_e2e(client, test_db):
    """Giao diện HTML `GET /student` nhúng JSON sạch cho `Chart.js`, hiển thị bản đồ 3 màu, 2 thanh M_th & M_code và thẻ Leitner."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        db.add(CourseEnrollment(student_id=student.id, course_id=course.id, diagnostic_completed=False))
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        q1 = db.query(Question).filter(Question.topic_id == t1.id).first()
        submit_quiz_attempt(db, student.id, course.id, [q1], {q1.id: _first_wrong_answer(q1)}, topic_id=t1.id)
    finally:
        db.close()

    _login(client, "student", "student123")
    res = client.get("/student")
    assert res.status_code == 200
    html = res.text
    assert "chart.umd.min.js" in html
    assert "studentTimelineChart" in html
    assert "studentErrorChart" in html
    assert "Bản đồ Cây Chủ đề 3 Màu" in html
    assert "Leitner đến hạn hôm nay" in html

    match = re.search(
        r'<script id="student-analytics-json" type="application/json">(.*?)</script>',
        html,
        flags=re.DOTALL,
    )
    assert match is not None
    embedded = json.loads(match.group(1))
    assert embedded["overview"]["total_topics"] == 4
    assert len(embedded["chart_timeline"]["labels"]) == 1


# ---------------------------------------------------------------------------
# 3. KIỂM THỬ DASHBOARD GIẢNG VIÊN CHẨN ĐOÁN LỚP HỌC & BẢO MẬT RBAC
# ---------------------------------------------------------------------------
def _create_extra_student(db, username: str, full_name: str) -> User:
    u = User(
        username=username,
        email=f"{username}@sv.smartlearn.edu.vn",
        full_name=full_name,
        password_hash=hash_password("student123"),
        role="student",
        is_active=True,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


def test_11_instructor_analytics_class_averages_m_th_vs_m_code_and_progress_diagnostic(test_db):
    """Kiểm chứng độ chính xác toán học của TB `P(t)`, tỷ lệ Diagnostic Test và Grouped Bar `M_th` vs `M_code` của lớp."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()

        s1 = db.query(User).filter(User.username == "student").one()
        s2 = _create_extra_student(db, "sv_thu_hai", "Trần Minh Khoa")

        # Ghi danh 2 SV: s1 đã hoàn thành Diagnostic (True), s2 chưa làm Diagnostic (False) => tỷ lệ 50.0%
        db.add(CourseEnrollment(student_id=s1.id, course_id=course.id, diagnostic_completed=True))
        db.add(CourseEnrollment(student_id=s2.id, course_id=course.id, diagnostic_completed=False))

        # Đánh dấu s1 hoàn thành toàn bộ bài giảng khóa PY-BASIC (100%), s2 chưa đọc bài nào (0%) => TB P(t) = 50.0%
        all_course_lessons = (
            db.query(Lesson)
            .join(Topic, Lesson.topic_id == Topic.id)
            .filter(Topic.course_id == course.id)
            .all()
        )
        for les in all_course_lessons:
            db.add(StudentLessonProgress(student_id=s1.id, lesson_id=les.id, is_completed=True))
        db.commit()

        # Tại T1: s1 làm đúng 100% câu Lý thuyết nhưng sai toàn bộ câu Code (M_th=100, M_code=0)
        #         s2 làm sai toàn bộ câu Lý thuyết nhưng đúng 100% câu Code + bài Coding Lab (M_th=0, M_code=100)
        # => Trung bình lớp tại T1 phải chính xác là: avg_theory_m = 50.0%, avg_code_m = 50.0%!
        t1_qs = db.query(Question).filter(Question.topic_id == t1.id).all()
        ex1 = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()

        s1_answers = {
            q.id: (_canonical_correct_answer(q) if q.skill_dimension == "theory" else _first_wrong_answer(q))
            for q in t1_qs
        }
        submit_quiz_attempt(db, s1.id, course.id, t1_qs, s1_answers, topic_id=t1.id)

        s2_answers = {
            q.id: (_canonical_correct_answer(q) if q.skill_dimension == "code" else _first_wrong_answer(q))
            for q in t1_qs
        }
        submit_quiz_attempt(db, s2.id, course.id, t1_qs, s2_answers, topic_id=t1.id)
        ok_exec = simulate_worker_execution(ex1.solution_code, ex1.test_cases)
        grade_coding_submission(db, s2.id, course.id, ex1, ex1.solution_code, ok_exec)

        analytics = get_instructor_course_analytics(db, course)
        assert analytics["overview"]["student_count"] == 2
        assert analytics["overview"]["diagnostic_completed_count"] == 1
        assert analytics["overview"]["diagnostic_completion_rate"] == 50.0
        assert analytics["overview"]["avg_progress_p"] == 50.0

        t1_stat = next(r for r in analytics["topics"] if r["topic_code"] == "T1")
        assert t1_stat["avg_theory_m"] == 50.0
        assert t1_stat["avg_code_m"] == 50.0
        assert analytics["grouped_bar_chart"]["avg_theory_m"][0] == 50.0
        assert analytics["grouped_bar_chart"]["avg_code_m"][0] == 50.0
    finally:
        db.close()


def test_12_instructor_analytics_root_gap_alert_and_blocked_student_count(test_db):
    """Dashboard Giảng viên phát hiện đúng chủ đề có tỷ lệ `Root Gap` cao nhất và số sinh viên đang bị chặn."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        t2 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T2").one()
        t1_qs = db.query(Question).filter(Question.topic_id == t1.id).all()
        t2_qs = db.query(Question).filter(Question.topic_id == t2.id).all()
        ex1 = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()

        s1 = db.query(User).filter(User.username == "student").one()
        s2 = _create_extra_student(db, "sv_gap_2", "Nguyễn Hoàng Nam")
        s3 = _create_extra_student(db, "sv_vung_3", "Phạm Thu Hà")

        for stu in (s1, s2, s3):
            db.add(CourseEnrollment(student_id=stu.id, course_id=course.id, diagnostic_completed=True))
        db.commit()

        # s1 & s2 đều mất gốc T1 (đủ độ tin cậy C >= 0.50 với 4 câu quiz + 1 bài code sai) rồi làm sai tiếp ở T2 -> T2 bị Root Gap do T1!
        bad_code = "print('wrong')"
        bad_exec = simulate_worker_execution(bad_code, ex1.test_cases)
        for stu in (s1, s2):
            submit_quiz_attempt(db, stu.id, course.id, t1_qs, {q.id: _first_wrong_answer(q) for q in t1_qs}, topic_id=t1.id)
            grade_coding_submission(db, stu.id, course.id, ex1, bad_code, bad_exec)
            submit_quiz_attempt(db, stu.id, course.id, t2_qs, {q.id: _first_wrong_answer(q) for q in t2_qs}, topic_id=t2.id)

        # s3 làm đúng toàn bộ T1 & T2
        ok_exec = simulate_worker_execution(ex1.solution_code, ex1.test_cases)
        submit_quiz_attempt(db, s3.id, course.id, t1_qs, {q.id: _canonical_correct_answer(q) for q in t1_qs}, topic_id=t1.id)
        grade_coding_submission(db, s3.id, course.id, ex1, ex1.solution_code, ok_exec)
        submit_quiz_attempt(db, s3.id, course.id, t2_qs, {q.id: _canonical_correct_answer(q) for q in t2_qs}, topic_id=t2.id)

        analytics = get_instructor_course_analytics(db, course)
        assert analytics["overview"]["students_with_root_gap_count"] == 2

        top_root = analytics["highest_root_gap_topic"]
        assert top_root is not None
        assert top_root["topic_code"] == "T2"
        assert top_root["root_gap_count"] == 2
        assert top_root["root_gap_rate"] == 66.67
        assert top_root["blocked_student_count"] == 2
    finally:
        db.close()


def test_13_instructor_analytics_5_error_groups_and_student_summary_table(test_db):
    """Dashboard Giảng viên tổng hợp đúng 5 nhóm lỗi sai của cả lớp, gợi ý chữa bài và bảng tổng hợp từng sinh viên."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        syntax_qs = [
            q for q in db.query(Question).filter(Question.topic_id == t1.id).all()
            if q.primary_error_type == "syntax"
        ]
        target_q = syntax_qs[0] if syntax_qs else db.query(Question).filter(Question.topic_id == t1.id).first()

        s1 = db.query(User).filter(User.username == "student").one()
        s2 = _create_extra_student(db, "sv_err_2", "Lê Thanh Tùng")
        db.add(CourseEnrollment(student_id=s1.id, course_id=course.id, diagnostic_completed=True))
        db.add(CourseEnrollment(student_id=s2.id, course_id=course.id, diagnostic_completed=False))
        db.commit()

        # Cả 2 sinh viên bỏ trống câu target_q -> ghi nhận lỗi primary_error_type của câu hỏi
        submit_quiz_attempt(db, s1.id, course.id, [target_q], {target_q.id: ""}, topic_id=t1.id)
        submit_quiz_attempt(db, s2.id, course.id, [target_q], {target_q.id: ""}, topic_id=t1.id)

        analytics = get_instructor_course_analytics(db, course)
        err_dist = analytics["error_distribution"]
        assert err_dist["keys"] == list(ERROR_TYPES)
        assert err_dist["total_occurrences"] == 2
        assert err_dist["dominant_error_type"] == target_q.primary_error_type
        assert err_dist["affected_students"][target_q.primary_error_type] == 2
        assert len(err_dist["teaching_advice_vi"]) > 15

        assert len(analytics["students"]) == 2
        usernames = {row["username"] for row in analytics["students"]}
        assert usernames == {"student", "sv_err_2"}
        for row in analytics["students"]:
            assert row["dominant_error_type"] == target_q.primary_error_type
    finally:
        db.close()


def test_14_instructor_analytics_empty_course_zero_students_safe(client, test_db):
    """Khóa học mới chưa có sinh viên nào vẫn trả về JSON & biểu đồ HTML sạch, không lỗi chia cho 0."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        inst = db.query(User).filter(User.username == "instructor").one()
        empty_course = Course(
            code="PY-EMPTY",
            title="Khóa học Mới Chưa Có Sinh viên",
            instructor_id=inst.id,
            is_published=True,
        )
        db.add(empty_course)
        db.flush()
        db.add(Topic(course_id=empty_course.id, code="E1", title="Chủ đề Khởi đầu", order_index=1))
        db.commit()
        cid = empty_course.id
    finally:
        db.close()

    _login(client, "instructor", "instructor123")
    api_res = client.get(f"/api/instructor/courses/{cid}/analytics")
    assert api_res.status_code == 200
    data = api_res.json()
    assert data["overview"]["student_count"] == 0
    assert data["overview"]["avg_progress_p"] == 0.0
    assert data["overview"]["diagnostic_completion_rate"] == 0.0
    assert data["grouped_bar_chart"]["avg_theory_m"] == [0.0]
    assert data["grouped_bar_chart"]["avg_code_m"] == [0.0]
    assert data["gap_alerts"] == []
    assert data["students"] == []

    html_res = client.get(f"/instructor/courses/{cid}/analytics")
    assert html_res.status_code == 200
    assert "Chưa có sinh viên nào ghi danh" in html_res.text


def test_15_instructor_dashboard_and_course_analytics_html_chartjs_e2e(client, test_db):
    """Trang `GET /instructor` và `GET /instructor/courses/{id}/analytics` hiển thị đầy đủ Chart.js & JSON hợp lệ."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        student = db.query(User).filter(User.username == "student").one()
        db.add(CourseEnrollment(student_id=student.id, course_id=course.id, diagnostic_completed=True))
        db.commit()
        cid = course.id
    finally:
        db.close()

    _login(client, "instructor", "instructor123")

    dash_res = client.get("/instructor")
    assert dash_res.status_code == 200
    assert "chart.umd.min.js" in dash_res.text
    assert f"/instructor/courses/{cid}/analytics" in dash_res.text

    detail_res = client.get(f"/instructor/courses/{cid}/analytics")
    assert detail_res.status_code == 200
    assert "classTopicMasteryChart" in detail_res.text
    assert "classErrorDistChart" in detail_res.text
    assert "Bảng Tổng hợp Chẩn đoán Từng Sinh viên trong Lớp" in detail_res.text

    match = re.search(
        r'<script id="course-analytics-json" type="application/json">(.*?)</script>',
        detail_res.text,
        flags=re.DOTALL,
    )
    assert match is not None
    parsed = json.loads(match.group(1))
    assert parsed["course"]["code"] == "PY-BASIC"
    assert len(parsed["grouped_bar_chart"]["labels"]) == 4


def test_16_rbac_403_between_instructors_students_and_admin_override(client, test_db):
    """Kiểm thử bảo mật RBAC 403 chặt chẽ giữa Sinh viên, Giảng viên khác chủ sở hữu và quyền toàn cục của Admin."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        other_inst = User(
            username="instructor_other",
            email="other_gv@smartlearn.edu.vn",
            full_name="Giảng viên Khác Bộ Môn",
            password_hash=hash_password("instructor123"),
            role="instructor",
            is_active=True,
        )
        db.add(other_inst)
        db.commit()
        cid = course.id
    finally:
        db.close()

    # 1. Sinh viên KHÔNG được xem API hoặc trang phân tích lớp học của Giảng viên -> 403
    _login(client, "student", "student123")
    assert client.get(f"/api/instructor/courses/{cid}/analytics").status_code == 403
    assert client.get(f"/instructor/courses/{cid}/analytics").status_code == 403
    client.post("/auth/logout", follow_redirects=False)

    # 2. Giảng viên KHÔNG được truy cập API phân tích cá nhân hoặc phiên ôn tập Leitner của Sinh viên -> 403
    _login(client, "instructor", "instructor123")
    assert client.get("/api/student/analytics").status_code == 403
    assert client.get("/student/leitner-review").status_code == 403
    assert client.post("/student/leitner-review", data={}).status_code == 403
    # Nhưng xem khóa học của chính mình -> 200 OK
    assert client.get(f"/api/instructor/courses/{cid}/analytics").status_code == 200
    client.post("/auth/logout", follow_redirects=False)

    # 3. Giảng viên thứ 2 (`instructor_other`) truy cập khóa học của `instructor` -> BỊ CHẶN 403 trên cả API & HTML!
    _login(client, "instructor_other", "instructor123")
    assert client.get(f"/api/instructor/courses/{cid}/analytics").status_code == 403
    assert client.get(f"/instructor/courses/{cid}/analytics").status_code == 403
    client.post("/auth/logout", follow_redirects=False)

    # 4. Admin có quyền xem toàn bộ khóa học trên cả API & HTML -> 200 OK
    _login(client, "admin", "admin123")
    assert client.get(f"/api/instructor/courses/{cid}/analytics").status_code == 200
    assert client.get(f"/instructor/courses/{cid}/analytics").status_code == 200
    assert client.get("/api/student/analytics").status_code == 200


def test_17_health_endpoint_stage_6_and_footer_metadata(client):
    """Endpoint `/health` báo cáo trạng thái DB & số bảng chuẩn, và trang chủ có đủ footer pháp lý."""
    h_res = client.get("/health")
    assert h_res.status_code == 200
    data = h_res.json()
    assert data["status"] == "ok"
    assert data["database"] == "ok"
    assert data["stage"] >= 6
    assert data["tables"] == 14

    home_res = client.get("/")
    assert home_res.status_code == 200
    assert "SmartLearn" in home_res.text
    assert "Leitner" in home_res.text
    assert "/app/terms" in home_res.text
    assert "/app/privacy" in home_res.text


def test_18_sample_curriculum_integrity_unchanged(test_db):
    """Đảm bảo ngân hàng học liệu gốc `sample_curriculum.json` giữ nguyên 8 chủ đề, 32 câu hỏi & 8 bài code."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        assert db.query(Topic).count() == 8
        assert db.query(Question).count() >= 32
        assert db.query(CodingExercise).count() >= 8
    finally:
        db.close()
