import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import (
    AssessmentAttempt,
    CodingExercise,
    CodingTestCase,
    Course,
    QUESTION_TYPES,
    Question,
    StudentItemState,
    Topic,
    User,
)
from app.seed import seed_initial_data
from app.services.coding_grader import (
    classify_coding_error,
    compute_coding_evidence,
    compute_coding_penalty_eta,
    grade_coding_submission,
    inspect_python_code_ast,
    simulate_worker_execution,
)
from app.services.quiz_grader import (
    compute_question_evidence,
    grade_single_question,
    matches_fill_in_answer,
)


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_stage3.db"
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


# ---------------------------------------------------------------------------
# 1. Kiểm thử Toán học Công thức e_q, Chấm 4 dạng Quiz & Gắn nhãn lỗi 2 cấp
# ---------------------------------------------------------------------------
def test_question_evidence_eq_anti_rote_formula():
    # Trả lời sai -> e_q = 0
    assert compute_question_evidence(is_correct=False, fail_count=0) == 0.0
    assert compute_question_evidence(is_correct=False, fail_count=2) == 0.0

    # Đúng ngay lần đầu (f_q = 0) -> e_q = 1.0
    assert compute_question_evidence(is_correct=True, fail_count=0) == 1.0

    # Từng sai 1 lần rồi làm lại đúng (f_q = 1) -> 1 / 1.35 = 0.7407 < 0.75 (chặn học vẹt câu cũ!)
    e_after_1_fail = compute_question_evidence(is_correct=True, fail_count=1)
    assert e_after_1_fail == 0.7407
    assert e_after_1_fail < 0.75

    # Sai 2 lần -> 1 / 1.70 = 0.5882
    assert compute_question_evidence(is_correct=True, fail_count=2) == 0.5882

    # Sai nhiều lần -> chạm sàn bảo vệ 0.50
    assert compute_question_evidence(is_correct=True, fail_count=6) == 0.50


def test_grade_all_four_question_types_and_two_level_error_classification():
    # 1. Concept MCQ với distractor_error_type riêng trên từng phương án nhiễu
    mcq = Question(
        id=101,
        topic_id=1,
        question_type="concept_mcq",
        skill_dimension="theory",
        difficulty_weight=1,
        prompt_md="Kết quả 7 / 2 và 7 // 2?",
        options_json=[
            {"key": "A", "text": "3.5 và 3", "distractor_error_type": None},
            {"key": "B", "text": "3 và 3", "distractor_error_type": "concept"},
            {"key": "D", "text": "TypeError", "distractor_error_type": "syntax"},
        ],
        correct_answer="A",
        primary_error_type="concept",
    )
    res_ok = grade_single_question(mcq, "a")
    assert res_ok["is_correct"] is True
    assert res_ok["detected_error_type"] is None

    # Chọn phương án D -> bắt đúng lỗi cấp phương án nhiễu `syntax` thay vì `concept`
    res_distractor = grade_single_question(mcq, "D")
    assert res_distractor["is_correct"] is False
    assert res_distractor["detected_error_type"] == "syntax"
    assert res_distractor["error_source"] == "distractor"

    # Bỏ trống -> fallback về primary_error_type `concept`
    res_blank = grade_single_question(mcq, "")
    assert res_blank["is_correct"] is False
    assert res_blank["is_blank"] is True
    assert res_blank["detected_error_type"] == "concept"
    assert res_blank["error_source"] == "question_primary"

    # 2. Fill-in-the-Code với so khớp AST tương đương an toàn
    assert matches_fill_in_answer("0<=score<=10", "0 <= score <= 10") is True
    assert matches_fill_in_answer("0 < score < 10", "0 <= score <= 10") is False
    assert matches_fill_in_answer("'PASS'", '"PASS"') is True
    assert matches_fill_in_answer("return x**2", "return x * x || return x ** 2") is True
    assert matches_fill_in_answer("def __init__(self,x):", "def __init__(self, x):") is True
    assert matches_fill_in_answer("def _init_(self, x):", "def __init__(self, x):") is False


# ---------------------------------------------------------------------------
# 2. Kiểm thử Công thức e_p, Phân tích AST Tĩnh, Timeout 3s & Bắt lỗi Thực thi
# ---------------------------------------------------------------------------
def test_coding_evidence_ep_and_penalty_eta_formula():
    # Debug tự nhiên 1..3 lần không bị phạt (eta_p = 1.0)
    assert compute_coding_penalty_eta(0) == 1.0
    assert compute_coding_penalty_eta(3) == 1.0
    assert compute_coding_evidence(1.0, fail_count=3) == 1.0

    # Nộp sai quá 3 lần bắt đầu giảm dần về sàn 0.75
    assert compute_coding_penalty_eta(6) == round(1.0 / 1.30, 4)
    assert compute_coding_penalty_eta(20) == 0.75
    assert compute_coding_evidence(0.8, fail_count=20) == 0.6


def test_static_ast_and_runtime_error_classification_for_coding():
    # 1. Lỗi cú pháp (dùng `=` trong `if`)
    ast_syn = inspect_python_code_ast("def f(x):\n    if x = 5:\n        return True")
    assert ast_syn["syntax_valid"] is False
    err_type, msg = classify_coding_error(ast_syn, [{"passed": False}])
    assert err_type == "syntax"
    assert "SyntaxError" in msg

    # 2. Lỗi OOP quên `self` hoặc viết nhầm `_init_` -> Syntax Error
    ast_no_self = inspect_python_code_ast("class Box:\n    def area():\n        return 10")
    assert ast_no_self["methods_missing_self"] == ["Box.area"]
    err_self, _ = classify_coding_error(ast_no_self, [{"passed": False}])
    assert err_self == "syntax"

    ast_bad_init = inspect_python_code_ast("class Box:\n    def _init_(self, w):\n        self.w = w")
    assert ast_bad_init["misspelled_init"] == ["Box._init_"]
    err_init, _ = classify_coding_error(ast_bad_init, [{"passed": False}])
    assert err_init == "syntax"

    # 3. Khung `pass` mặc định chưa cài đặt -> Application Error
    ast_stub = inspect_python_code_ast("def solve(n: int) -> int:\n    # TODO\n    pass\n")
    assert ast_stub["is_stub_only"] is True
    err_stub, _ = classify_coding_error(ast_stub, [{"passed": False}])
    assert err_stub == "application"

    # 4. Vòng lặp vô hạn `while True:` bị ngắt cứng bởi timeout -> Logic Error
    dummy_tc = CodingTestCase(
        id=1,
        exercise_id=1,
        input_data="print(loop_forever(5))",
        expected_output="5",
        is_hidden=False,
        order_index=1,
    )
    infinite_code = "def loop_forever(n):\n    while n > 0:\n        pass\n    return n\n"
    worker_res = simulate_worker_execution(infinite_code, [dummy_tc], time_limit_sec=0.6)
    assert worker_res[0]["timed_out"] is True
    assert worker_res[0]["exception_type"] == "TimeoutError"

    ast_inf = inspect_python_code_ast(infinite_code)
    err_timeout, _ = classify_coding_error(
        ast_inf,
        [{"passed": False, "timed_out": True, "exception_type": "TimeoutError"}],
    )
    assert err_timeout == "logic"

    # 5. Chế độ đọc `input()` từ stdin
    stdin_tc = CodingTestCase(
        id=2,
        exercise_id=1,
        input_data="21",
        expected_output="42",
        is_hidden=False,
        order_index=1,
    )
    stdin_code = "val = int(input())\nprint(val * 2)\n"
    stdin_res = simulate_worker_execution(stdin_code, [stdin_tc], time_limit_sec=2.0)
    assert stdin_res[0]["exception_type"] is None
    assert stdin_res[0]["actual_output"].strip() == "42"


# ---------------------------------------------------------------------------
# 3. Kiểm chứng Toàn bộ Học liệu Mẫu 8 Chủ đề (32 Câu hỏi & 8 Lời giải Code)
# ---------------------------------------------------------------------------
def test_all_8_topics_have_4_question_types_and_verified_coding_solutions(test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        topics = db.query(Topic).order_by(Topic.course_id.asc(), Topic.order_index.asc()).all()
        assert len(topics) == 8
        assert db.query(Question).count() >= 32
        assert db.query(CodingExercise).count() >= 8

        student = db.query(User).filter(User.username == "student").first()

        for t in topics:
            q_types = {q.question_type for q in db.query(Question).filter(Question.topic_id == t.id).all()}
            assert q_types == set(QUESTION_TYPES), f"Chủ đề {t.code} thiếu dạng câu hỏi!"

            exercises = db.query(CodingExercise).filter(CodingExercise.topic_id == t.id).all()
            assert len(exercises) >= 1
            for ex in exercises:
                assert ex.solution_code, f"Bài tập '{ex.title}' thiếu solution_code"
                exec_res = simulate_worker_execution(ex.solution_code, ex.test_cases, time_limit_sec=3.0)
                graded = grade_coding_submission(
                    db=db,
                    student_id=student.id,
                    course_id=t.course_id,
                    exercise=ex,
                    submitted_code=ex.solution_code,
                    execution_results=exec_res,
                    record_attempt=False,
                )
                assert graded["all_passed"] is True, f"Lời giải mẫu '{ex.title}' ({t.code}) không pass 100%!"
    finally:
        db.close()


# ---------------------------------------------------------------------------
# 4. Kiểm thử End-to-End Luồng Làm Quiz, Chống Học Vẹt & Bảo mật Test Case Ẩn
# ---------------------------------------------------------------------------
def test_student_topic_quiz_e2e_and_repeat_discounting(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").first()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").first()
        questions = (
            db.query(Question)
            .filter(Question.topic_id == t1.id)
            .order_by(Question.difficulty_weight.asc(), Question.id.asc())
            .all()
        )
        course_id, t1_id = course.id, t1.id
        q_list = [(q.id, q.question_type, q.correct_answer) for q in questions]
    finally:
        db.close()

    _login(client, "student", "student123")

    # Mở trang Topic Quiz T1
    page = client.get(f"/courses/{course_id}/topics/{t1_id}/quiz")
    assert page.status_code == 200
    assert "Topic Quiz" in page.text

    # Lần 1: Cố tình trả lời SAI câu đầu tiên (chọn D -> Syntax Error trên phương án nhiễu)
    first_qid = q_list[0][0]
    payload_attempt_1 = {}
    for qid, _, corr in q_list:
        payload_attempt_1[f"q_{qid}"] = "D" if qid == first_qid else corr.split("||")[0].strip()

    res1 = client.post(f"/courses/{course_id}/topics/{t1_id}/quiz", data=payload_attempt_1)
    assert res1.status_code == 200
    assert "Syntax Error" in res1.text

    # Lần 2: Làm lại đúng 100% cả 4 câu cũ -> Điểm bài là 100%, nhưng e_q của câu từng sai bị chiết khấu 0.7407 < 0.75!
    payload_attempt_2 = {
        f"q_{qid}": corr.split("||")[0].strip()
        for qid, _, corr in q_list
    }
    res2 = client.post(f"/courses/{course_id}/topics/{t1_id}/quiz", data=payload_attempt_2)
    assert res2.status_code == 200
    assert "0.7407" in res2.text

    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").first()
        st = (
            db.query(StudentItemState)
            .filter(StudentItemState.student_id == student.id, StudentItemState.question_id == first_qid)
            .first()
        )
        assert st is not None
        assert st.fail_count == 1
        assert st.attempt_count == 2
        assert st.last_is_correct is True
        assert st.effective_evidence == 0.7407

        attempts = (
            db.query(AssessmentAttempt)
            .filter(AssessmentAttempt.student_id == student.id, AssessmentAttempt.mode == "topic_quiz")
            .all()
        )
        assert len(attempts) == 2
    finally:
        db.close()


def test_coding_lab_2col_hidden_testcase_confidentiality_and_submit_e2e(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").first()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").first()
        ex = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()
        tcs = sorted(ex.test_cases, key=lambda c: (c.order_index, c.id))
        course_id, t1_id, ex_id = course.id, t1.id, ex.id
        solution_code = ex.solution_code
        hidden_tc = next(c for c in tcs if c.is_hidden)
        hidden_input_secret = hidden_tc.input_data
    finally:
        db.close()

    _login(client, "student", "student123")

    # 1. Giao diện 2 cột CodeMirror + Pyodide Worker: KHÔNG được lộ nội dung Test Case ẩn trên HTML
    lab_html = client.get(f"/courses/{course_id}/topics/{t1_id}/coding/{ex_id}")
    assert lab_html.status_code == 200
    assert "codemirror.min.js" in lab_html.text
    assert "pyodide_worker.js" not in lab_html.text or "coding_lab.js" in lab_html.text
    assert hidden_input_secret not in lab_html.text

    # 2. API `/api/coding/{id}/test-suite`: Test Case ẩn KHÔNG có trường `expected_output`
    suite_res = client.get(f"/api/coding/{ex_id}/test-suite")
    assert suite_res.status_code == 200
    suite_json = suite_res.json()
    for item in suite_json["test_cases"]:
        if item["is_hidden"]:
            assert "expected_output" not in item
        else:
            assert "expected_output" in item

    # 3. Nộp mã bị lỗi điều kiện biên (`score > 5.0` thay vì `score >= 5.0`) -> Logic Error (2/3 pass)
    buggy_code = "def classify_grade(score: float) -> str:\n    return 'PASS' if score > 5.0 else 'FAIL'\n"
    db = SessionLocal()
    try:
        ex_obj = db.get(CodingExercise, ex_id)
        buggy_exec = simulate_worker_execution(buggy_code, ex_obj.test_cases)
        ok_exec = simulate_worker_execution(solution_code, ex_obj.test_cases)
    finally:
        db.close()

    sub_fail = client.post(
        f"/api/coding/{ex_id}/submit",
        json={"code": buggy_code, "execution_results": buggy_exec},
    )
    assert sub_fail.status_code == 200
    fail_data = sub_fail.json()
    assert fail_data["all_passed"] is False
    assert fail_data["passed_count"] == 2
    assert fail_data["total_count"] == 3
    assert fail_data["detected_error_type"] == "logic"
    # Đảm bảo báo cáo trả về vẫn che hoàn toàn input/expected/actual của Test Case ẩn
    hidden_report = next(r for r in fail_data["test_results"] if r["is_hidden"])
    assert hidden_report["input_data"] is None
    assert hidden_report["expected_output"] is None
    assert hidden_report["actual_output"] is None

    # 4. Sửa lại lời giải đúng ở lần nộp thứ 2 (f_p = 1 <= 3 nên không bị phạt eta_p = 1.0 -> e_p = 1.0)
    sub_ok = client.post(
        f"/api/coding/{ex_id}/submit",
        json={"code": solution_code, "execution_results": ok_exec},
    )
    assert sub_ok.status_code == 200
    ok_data = sub_ok.json()
    assert ok_data["all_passed"] is True
    assert ok_data["fail_count"] == 1
    assert ok_data["penalty_eta"] == 1.0
    assert ok_data["effective_evidence"] == 1.0
    assert ok_data["detected_error_type"] is None


# ---------------------------------------------------------------------------
# 5. Kiểm thử CRUD Giảng viên cho Câu hỏi 4 dạng & Bài tập Code + Phân quyền
# ---------------------------------------------------------------------------
def test_instructor_question_and_coding_exercise_crud_and_rbac(client, test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        t1 = db.query(Topic).filter(Topic.code == "T1").first()
        t1_id = t1.id
    finally:
        db.close()

    # Sinh viên bị chặn 403 khi truy cập form tạo câu hỏi / bài tập code của giảng viên
    _login(client, "student", "student123")
    assert client.get(f"/instructor/topics/{t1_id}/questions/new").status_code == 403
    assert client.get(f"/instructor/topics/{t1_id}/coding/new").status_code == 403
    client.post("/auth/logout", follow_redirects=False)

    # Giảng viên đăng nhập tạo mới 1 câu Fill-in-the-Code và 1 bài tập Gõ Code có Test mẫu + ẩn
    _login(client, "instructor", "instructor123")

    q_create = client.post(
        f"/instructor/topics/{t1_id}/questions/create",
        data={
            "question_type": "fill_in_code",
            "skill_dimension": "code",
            "difficulty_weight": "2",
            "primary_error_type": "syntax",
            "prompt_md": "Điền toán tử chia lấy phần dư của `a` cho `b`:",
            "code_snippet": "rem = ___",
            "correct_answer": "a % b",
            "explanation_md": "Toán tử `%` trả về số dư phép chia nguyên.",
        },
        follow_redirects=True,
    )
    assert q_create.status_code == 200
    assert "Đã thêm câu hỏi mới" in q_create.text

    ex_create = client.post(
        f"/instructor/topics/{t1_id}/coding/create",
        data={
            "title": "Tính giá trị tuyệt đối tùy chỉnh",
            "primary_error_type": "logic",
            "difficulty_weight": "1",
            "time_limit_sec": "3",
            "problem_md": "Viết hàm `my_abs(x)` trả về giá trị không âm của `x`.",
            "starter_code": "def my_abs(x):\n    pass\n",
            "solution_code": "def my_abs(x):\n    return -x if x < 0 else x\n",
            "hint_level_1": "Kiểm tra `x < 0`.",
            "hint_level_2": "Kiểm tra cả `x == 0`.",
            "tc_input": ["print(my_abs(-9))", "print(my_abs(0))"],
            "tc_expected": ["9", "0"],
            "tc_description": ["Số âm", "Biên 0"],
            "tc_hidden_flag": ["0", "1"],
        },
        follow_redirects=True,
    )
    assert ex_create.status_code == 200
    assert "Tính giá trị tuyệt đối tùy chỉnh" in ex_create.text

    db = SessionLocal()
    try:
        new_q = db.query(Question).filter(Question.prompt_md.like("%chia lấy phần dư%")).first()
        new_ex = db.query(CodingExercise).filter(CodingExercise.title == "Tính giá trị tuyệt đối tùy chỉnh").first()
        assert new_q is not None
        assert new_ex is not None
        assert len(new_ex.test_cases) == 2
        assert sum(1 for tc in new_ex.test_cases if tc.is_hidden) == 1
        new_q_id, new_ex_id = new_q.id, new_ex.id
    finally:
        db.close()

    # Xóa thử nghiệm để xác nhận vòng đời CRUD khép kín
    assert client.post(f"/instructor/questions/{new_q_id}/delete", follow_redirects=False).status_code == 303
    assert client.post(f"/instructor/coding/{new_ex_id}/delete", follow_redirects=False).status_code == 303


def test_coding_grader_enforces_real_numpy_import_when_required(test_db):
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        topic = db.query(Topic).first()
        student = db.query(User).filter(User.role == "student").first()
        ex = CodingExercise(
            topic_id=topic.id,
            title="Kiểm thử NumPy thật",
            problem_md="Dùng `numpy` tính tổng mảng.",
            starter_code="import numpy as np\ndef sum_arr(xs):\n    pass\n",
            solution_code="import numpy as np\ndef sum_arr(xs):\n    return int(np.sum(np.array(xs)))\n",
            difficulty_weight=1,
            primary_error_type="application",
            time_limit_sec=10,
        )
        db.add(ex)
        db.flush()
        tc = CodingTestCase(
            exercise_id=ex.id,
            input_data="print(sum_arr([1, 2, 3]))",
            expected_output="6",
            is_hidden=False,
            order_index=1,
            description="Tổng cơ bản",
        )
        db.add(tc)
        db.commit()
        db.refresh(ex)

        # 1. Nộp code dùng Python thuần KHÔNG import numpy -> phải bị từ chối
        fake_code = "def sum_arr(xs):\n    return sum(xs)\n"
        fake_exec = simulate_worker_execution(fake_code, ex.test_cases, time_limit_sec=5)
        graded_fake = grade_coding_submission(
            db=db,
            student_id=student.id,
            course_id=topic.course_id,
            exercise=ex,
            submitted_code=fake_code,
            execution_results=fake_exec,
            record_attempt=False,
        )
        assert graded_fake["all_passed"] is False
        assert "numpy" in graded_fake["diagnostic_message"].lower()

        # 2. Nộp code dùng numpy thật -> PASS 100%
        real_exec = simulate_worker_execution(ex.solution_code, ex.test_cases, time_limit_sec=10)
        graded_real = grade_coding_submission(
            db=db,
            student_id=student.id,
            course_id=topic.course_id,
            exercise=ex,
            submitted_code=ex.solution_code,
            execution_results=real_exec,
            record_attempt=False,
        )
        assert graded_real["all_passed"] is True
    finally:
        db.close()
