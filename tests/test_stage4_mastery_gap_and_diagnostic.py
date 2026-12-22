"""
Bộ Kiểm thử Biên Toán học & Tích hợp Tự động Chặng 4 (24 Test Cases):
- Mô hình năng lực kép M_th(t), M_code(t), Độ tin cậy C(t), Sàn kép (M_th >= 60 & M_code >= 65)
- Chống tăng điểm ảo khi làm lặp câu hỏi cũ e_q <= 0.7407 < 0.75 & hệ số phạt debug code eta_p
- Độc lập hoàn toàn giữa Tiến độ đọc bài giảng P(t) và Điểm năng lực M(t)
- Thuật toán Phát hiện Lỗ hổng Kiến thức Gốc (Knowledge Gap Detection) trên đồ thị DAG (kể cả liên môn)
- Luồng Diagnostic Test (12–16 câu theo thứ tự Topo), Mini-Check 4 câu và lịch sử MasterySnapshot.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import (
    AssessmentAttempt,
    CodingExercise,
    Course,
    CourseEnrollment,
    Lesson,
    MasterySnapshot,
    Question,
    SystemSetting,
    Topic,
    User,
)
from app.seed import seed_initial_data
from app.services.coding_grader import (
    compute_coding_evidence,
    compute_coding_penalty_eta,
    simulate_worker_execution,
)
from app.services.diagnostic_service import build_diagnostic_test, build_mini_check
from app.services.gap_detector import analyze_dag_gaps, analyze_student_course_gaps
from app.services.mastery_engine import (
    DEFAULT_MASTERY_THRESHOLDS,
    compute_confidence,
    compute_student_topic_mastery,
    compute_topic_mastery_from_items,
    determine_dominant_error_type,
    load_mastery_thresholds,
)
from app.services.progress_service import set_lesson_completion
from app.services.quiz_grader import compute_question_evidence


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_stage4.db"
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


def _make_metrics(
    th_m: float,
    cd_m: float,
    u_th: int = 3,
    u_code: int = 5,
    thresholds: dict | None = None,
) -> dict:
    """Helper tạo nhanh hồ sơ năng lực chủ đề chuẩn hóa từ điểm M_th, M_code và số câu độc nhất."""
    th_items = [(1, th_m / 100.0) for _ in range(u_th)]
    cd_items = [(1, cd_m / 100.0) for _ in range(u_code)]
    return compute_topic_mastery_from_items(
        theory_items=th_items,
        code_items=cd_items,
        thresholds=thresholds,
    )


# ===========================================================================
# NHÓM 1: KIỂM THỬ BIÊN TOÁN HỌC M_th, M_code, C(t), e_q, SÀN KÉP (15 CASES)
# ===========================================================================
def test_01_proposal_section_7_1_numerical_example_o3_encapsulation():
    """Đối chiếu chính xác ví dụ minh họa chủ đề O3 trong Mục 7.1 Đề xuất Đề tài."""
    e_retry_1 = compute_question_evidence(is_correct=True, fail_count=1)  # 0.7407
    theory_items = [(1, 1.0), (2, 1.0), (2, e_retry_1)]
    code_items = [(2, 1.0), (2, 0.0), (3, e_retry_1), (3, 0.0)]

    # Kiểm tra với cặp trọng số 0.35 / 0.65 trong hộp ví dụ minh họa Mục 7.1
    custom_cfg = dict(DEFAULT_MASTERY_THRESHOLDS, theory_weight=0.35, code_weight=0.65)
    m = compute_topic_mastery_from_items(
        theory_items=theory_items,
        code_items=code_items,
        progress_p=100.0,
        thresholds=custom_cfg,
    )
    assert m["progress_p"] == 100.0
    assert m["confidence_th"] == 1.0
    assert m["confidence_code"] == 0.8
    assert m["confidence_c"] == 0.9
    assert 89.60 <= m["theory_m"] <= 89.65
    assert 42.20 <= m["code_m"] <= 42.25
    assert 52.90 <= m["effective_m"] <= 52.96
    assert m["mastery_status"] == "in_progress"
    assert m["has_skill_imbalance"] is True
    assert m["imbalance_direction"] == "theory_strong_code_weak"


def test_02_low_data_single_correct_answer_prevents_premature_mastery():
    """Biên ít dữ liệu (1/1 câu Lý thuyết đúng = 100%): C(t) thấp ngăn báo Thành thạo sớm."""
    m = compute_topic_mastery_from_items(theory_items=[(2, 1.0)], code_items=[])
    assert m["theory_m"] == 100.0
    assert m["code_m"] == 0.0
    assert m["confidence_c"] == round(0.5 * (1 / 3), 4)  # 0.1667
    assert m["effective_m"] == round(40.0 * m["confidence_c"], 2)  # 6.67%
    assert m["meets_confidence"] is False
    assert m["mastery_status"] == "in_progress"


def test_03_low_data_both_skills_1_of_1_each_still_blocks_mastery():
    """Biên ít dữ liệu trên cả 2 trục (1 câu LT đúng + 1 bài Code đúng => M_raw = 100%): vẫn bị chặn bởi C(t) = 0.2667."""
    m = compute_topic_mastery_from_items(theory_items=[(3, 1.0)], code_items=[(3, 1.0)])
    assert m["theory_m"] == 100.0
    assert m["code_m"] == 100.0
    assert m["raw_m"] == 100.0
    assert m["confidence_c"] == round(0.5 * (1 / 3) + 0.5 * (1 / 5), 4)  # 0.2667
    assert m["effective_m"] == 26.67
    assert m["mastery_status"] == "in_progress"


def test_04_low_data_zero_correct_classified_as_weak():
    """Ít dữ liệu nhưng trả lời sai toàn bộ (0/2 câu): phải phân loại ngay vào trạng thái `weak`."""
    m = compute_topic_mastery_from_items(theory_items=[(1, 0.0)], code_items=[(2, 0.0)])
    assert m["observed_m"] == 0.0
    assert m["effective_m"] == 0.0
    assert m["mastery_status"] == "weak"


def test_05_anti_rote_learning_100_percent_retry_old_questions_cannot_reach_mastered():
    """
    Biên học vẹt: Từng làm sai 1 lần trên toàn bộ 3 câu LT & 5 câu Code (f_q = 1),
    sau đó làm lại đúng 100% câu cũ => e_q = 0.7407 < 0.75 => M(t) = 74.07% < 75.0% => KHÔNG THỂ đạt Mastered.
    """
    e_q = compute_question_evidence(is_correct=True, fail_count=1)
    assert e_q == 0.7407

    m = compute_topic_mastery_from_items(
        theory_items=[(2, e_q)] * 3,
        code_items=[(3, e_q)] * 5,
        discounted_correct_count=8,
    )
    assert m["confidence_c"] == 1.0
    assert m["theory_m"] == 74.07
    assert m["code_m"] == 74.07
    assert m["effective_m"] == 74.07
    assert m["effective_m"] < 75.0
    assert m["mastery_status"] == "in_progress"
    assert m["is_rote_capped"] is True


def test_06_rote_discount_floor_clamps_at_0_50_and_resets_to_zero_on_new_failure():
    """Kiểm chứng sàn bảo vệ e_q >= 0.50 khi sai nhiều lần rồi sửa đúng, và về 0 ngay khi làm sai lại."""
    assert compute_question_evidence(is_correct=True, fail_count=10) == 0.50
    assert compute_question_evidence(is_correct=False, fail_count=10) == 0.0


def test_07_coding_exercise_natural_debug_tolerance_and_excess_retry_penalty():
    """Bài tập gõ code: cho phép debug tự nhiên 1–3 lần không phạt (eta_p = 1.0), trên 3 lần giảm về sàn 0.75."""
    assert compute_coding_penalty_eta(1) == 1.0
    assert compute_coding_penalty_eta(3) == 1.0
    assert compute_coding_evidence(best_pass_rate=1.0, fail_count=3) == 1.0

    eta_5 = compute_coding_penalty_eta(5)  # 1 / (1 + 0.2) = 0.8333
    assert eta_5 == 0.8333
    assert compute_coding_evidence(best_pass_rate=1.0, fail_count=5) == 0.8333
    assert compute_coding_penalty_eta(25) == 0.75


def test_08_skill_imbalance_theory_100_code_35_blocked_and_flagged():
    """Biên lệch kỹ năng Mục 8.1: Lý thuyết 100% nhưng Code 35% (C = 1.0) => M = 61%, bị chặn Mastered & báo lệch."""
    m = _make_metrics(th_m=100.0, cd_m=35.0, u_th=3, u_code=5)
    assert m["confidence_c"] == 1.0
    assert m["raw_m"] == 61.0
    assert m["effective_m"] == 61.0
    assert m["meets_theory_floor"] is True
    assert m["meets_code_floor"] is False
    assert m["mastery_status"] == "in_progress"
    assert m["has_skill_imbalance"] is True
    assert m["imbalance_direction"] == "theory_strong_code_weak"


def test_09_dual_floor_blocks_mastered_when_m_above_75_but_code_below_65():
    """Sàn kép chiều Code: M_th = 100%, M_code = 62%, C = 1.0 => M(t) = 77.2% >= 75% nhưng vẫn bị chặn do M_code < 65%."""
    m = _make_metrics(th_m=100.0, cd_m=62.0, u_th=3, u_code=5)
    assert m["effective_m"] == 77.2
    assert m["meets_mastery"] is True
    assert m["meets_confidence"] is True
    assert m["meets_code_floor"] is False
    assert m["mastery_status"] == "in_progress"

    gaps = analyze_dag_gaps(nodes=[1], edges=[], metrics_by_topic={1: m})
    assert gaps[1]["gap_type"] == "skill_imbalance"


def test_10_dual_floor_blocks_mastered_when_m_above_75_but_theory_below_60():
    """Sàn kép chiều Lý thuyết: M_th = 55% < 60%, M_code = 95%, C = 1.0 => M(t) = 79.0% >= 75% nhưng bị chặn do M_th < 60%."""
    m = _make_metrics(th_m=55.0, cd_m=95.0, u_th=3, u_code=5)
    assert m["effective_m"] == 79.0
    assert m["meets_mastery"] is True
    assert m["meets_theory_floor"] is False
    assert m["mastery_status"] == "in_progress"

    gaps = analyze_dag_gaps(nodes=[1], edges=[], metrics_by_topic={1: m})
    assert gaps[1]["gap_type"] == "skill_imbalance"
    assert gaps[1]["imbalance_direction"] == "code_strong_theory_weak"


def test_11_exact_mastered_recognition_when_all_four_conditions_satisfied():
    """Công nhận Mastered khi thỏa mãn đồng thời cả 4 ngưỡng (kể cả ngay tại biên C=0.80, M_th=80, M_code=95)."""
    m = _make_metrics(th_m=80.0, cd_m=95.0, u_th=3, u_code=4)
    # C = 0.5 * 1.0 + 0.5 * 0.8 = 0.90 >= 0.75; M_raw = 0.4*80 + 0.6*95 = 89.0; M = 80.1 >= 75.0
    assert m["confidence_c"] == 0.9
    assert m["effective_m"] == 80.1
    assert m["mastery_status"] == "mastered"

    gaps = analyze_dag_gaps(nodes=[1], edges=[], metrics_by_topic={1: m})
    assert gaps[1]["gap_type"] == "none"


def test_12_difficulty_weights_w1_w2_w3_impact_dimension_scores():
    """Trọng số độ khó w in {1, 2, 3}: đúng câu Vận dụng (w=3) phải đóng góp gấp 3 lần câu Nhận biết (w=1)."""
    hard_pass = compute_topic_mastery_from_items(theory_items=[(1, 0.0), (3, 1.0)], code_items=[])
    easy_pass = compute_topic_mastery_from_items(theory_items=[(1, 1.0), (3, 0.0)], code_items=[])
    assert hard_pass["theory_m"] == 75.0
    assert easy_pass["theory_m"] == 25.0


def test_13_lesson_progress_100_percent_strictly_independent_from_mastery(test_db):
    """Đọc xong 100% bài giảng P(t) = 100% tuyệt đối KHÔNG sinh điểm năng lực M_th, M_code, C(t) hay M(t)."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").first()
        t1 = db.query(Topic).filter(Topic.code == "T1").first()
        for lesson in db.query(Lesson).filter(Lesson.topic_id == t1.id).all():
            set_lesson_completion(db, student.id, lesson.id, is_completed=True)

        m = compute_student_topic_mastery(db, student_id=student.id, topic_id=t1.id)
        assert m["progress_p"] == 100.0
        assert m["theory_m"] == 0.0
        assert m["code_m"] == 0.0
        assert m["confidence_c"] == 0.0
        assert m["effective_m"] == 0.0
        assert m["mastery_status"] == "not_started"
    finally:
        db.close()


def test_14_dominant_error_type_prioritizes_active_errors_then_historical():
    """Nhóm lỗi chiếm ưu thế ưu tiên lỗi chưa sửa hiện tại; khi đã Mastered thì xóa cảnh báo lỗi cũ."""
    records = [
        {"error_type": "concept", "weight": 3, "fail_count": 3, "last_is_correct": True},
        {"error_type": "logic", "weight": 2, "fail_count": 1, "last_is_correct": False},
    ]
    assert determine_dominant_error_type(records, mastery_status="in_progress") == "logic"

    resolved_records = [
        {"error_type": "concept", "weight": 3, "fail_count": 2, "last_is_correct": True},
    ]
    assert determine_dominant_error_type(resolved_records, mastery_status="in_progress") == "concept"
    assert determine_dominant_error_type(resolved_records, mastery_status="mastered") is None


def test_15_admin_system_settings_override_dynamically_updates_mastery_calculation(test_db):
    """Thay đổi ngưỡng `system_settings` trong CSDL phải phản ánh tức thời vào bộ tính năng lực."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        db.get(SystemSetting, "min_theory_questions").setting_value = "2"
        db.get(SystemSetting, "min_code_exercises").setting_value = "2"
        db.commit()

        cfg = load_mastery_thresholds(db)
        assert cfg["min_theory_questions"] == 2.0
        assert cfg["min_code_exercises"] == 2.0

        c_total, c_th, c_cd = compute_confidence(2, 2, cfg["min_theory_questions"], cfg["min_code_exercises"])
        assert (c_total, c_th, c_cd) == (1.0, 1.0, 1.0)
    finally:
        db.close()


# ===========================================================================
# NHÓM 2: THUẬT TOÁN KNOWLEDGE GAP DETECTION TRÊN DAG (5 CASES)
# ===========================================================================
def test_16_dag_gap_detection_selects_deepest_root_ancestor_by_topological_order():
    """Chuỗi 1 -> 2 -> 3 -> 4: cả đỉnh 1, 2 và 4 đều yếu => Đỉnh 4 phải chỉ đúng Root Gap tại đỉnh 1 (gần gốc nhất)."""
    nodes = [1, 2, 3, 4]
    edges = [(1, 2), (2, 3), (3, 4)]
    metrics = {
        1: _make_metrics(th_m=40.0, cd_m=30.0),  # Yếu (Root)
        2: _make_metrics(th_m=45.0, cd_m=40.0),  # Yếu trung gian
        3: _make_metrics(th_m=85.0, cd_m=85.0),  # Tốt
        4: _make_metrics(th_m=50.0, cd_m=35.0),  # Yếu tại đỉnh đang xét
    }
    reports = analyze_dag_gaps(nodes, edges, metrics, topic_labels={1: "T1", 2: "T2", 3: "T3", 4: "T4"})
    assert reports[4]["gap_type"] == "root_gap"
    assert reports[4]["root_gap_topic_id"] == 1
    assert reports[4]["weak_ancestors"] == [1, 2]
    assert reports[4]["gap_trace_path"] == [1, 2, 3, 4]
    assert reports[1]["is_root_gap_source"] is True
    assert reports[1]["blocking_factor"] == 1.0


def test_17_dag_gap_detection_diamond_topology_root_vs_branch():
    """Đồ thị kim cương T1 -> T2, T2 -> T3, T2 -> T4, T3 -> T4: T1 vững, T2 & T3 yếu => T4 chọn T2 làm Root Gap."""
    nodes = [1, 2, 3, 4]
    edges = [(1, 2), (2, 3), (2, 4), (3, 4)]
    metrics = {
        1: _make_metrics(th_m=90.0, cd_m=90.0),  # Mastered
        2: _make_metrics(th_m=70.0, cd_m=45.0),  # M_code = 45 < 55 => Yếu
        3: _make_metrics(th_m=40.0, cd_m=40.0),  # Yếu hậu duệ của 2
        4: _make_metrics(th_m=50.0, cd_m=40.0),  # Yếu
    }
    reports = analyze_dag_gaps(nodes, edges, metrics)
    assert reports[1]["gap_type"] == "none"
    assert reports[2]["gap_type"] == "local_gap"  # T1 đã vững nên tại bản thân T2 là local_gap nhưng là nguồn chặn hậu duệ
    assert reports[2]["is_root_gap_source"] is True
    assert reports[4]["gap_type"] == "root_gap"
    assert reports[4]["root_gap_topic_id"] == 2
    assert reports[4]["gap_trace_path"] == [2, 4]


def test_18_dag_gap_detection_local_gap_when_all_prerequisites_strong():
    """Khi toàn bộ tổ tiên Anc(v) đều vững (C >= 0.50, M >= 60, M_code >= 55) mà v yếu => kết luận Local Gap."""
    nodes = [1, 2, 3]
    edges = [(1, 2), (2, 3)]
    metrics = {
        1: _make_metrics(th_m=88.0, cd_m=86.0),
        2: _make_metrics(th_m=82.0, cd_m=80.0),
        3: _make_metrics(th_m=55.0, cd_m=40.0),
    }
    reports = analyze_dag_gaps(nodes, edges, metrics)
    assert reports[3]["gap_type"] == "local_gap"
    assert reports[3]["root_gap_topic_id"] is None
    assert reports[3]["needs_mini_check"] is False


def test_19_dag_gap_detection_direct_parent_low_confidence_proposes_mini_check():
    """Bước 2 Mục 7.2: Khi v điểm thấp và cha trực tiếp u in Pred(v) có C(u) < 0.50 => đề xuất Mini-Check 4 câu tại u."""
    nodes = [1, 2]
    edges = [(1, 2)]
    metrics = {
        1: compute_topic_mastery_from_items(theory_items=[(1, 1.0)], code_items=[]),  # C(1) = 0.1667 < 0.50
        2: _make_metrics(th_m=40.0, cd_m=30.0),
    }
    reports = analyze_dag_gaps(nodes, edges, metrics)
    assert reports[2]["needs_mini_check"] is True
    assert reports[2]["mini_check_topic_ids"] == [1]
    assert reports[2]["gap_type"] == "local_gap"


def test_20_dag_no_false_root_gap_on_partial_confidence_100_percent_ancestors():
    """
    Chống báo lỗ hổng giả sau Diagnostic Test (2 câu LT + 2 câu Code => C = 0.5333):
    Sinh viên làm đúng 100% ở T1, T2, T3 nhưng đúng 0% ở T4 => T4 phải là `local_gap`, KHÔNG báo nhầm Root Gap ở T1.
    """
    nodes = [1, 2, 3, 4]
    edges = [(1, 2), (2, 3), (2, 4), (3, 4)]
    strong_diag = _make_metrics(th_m=100.0, cd_m=100.0, u_th=2, u_code=2)
    assert strong_diag["confidence_c"] == 0.5333
    assert strong_diag["effective_m"] == 53.33  # < 60 chỉ do C = 0.5333

    metrics = {
        1: strong_diag,
        2: strong_diag,
        3: strong_diag,
        4: _make_metrics(th_m=0.0, cd_m=0.0, u_th=2, u_code=2),
    }
    reports = analyze_dag_gaps(nodes, edges, metrics)
    assert reports[1]["gap_type"] == "none"
    assert reports[2]["gap_type"] == "none"
    assert reports[3]["gap_type"] == "none"
    assert reports[4]["gap_type"] == "local_gap"
    assert reports[4]["root_gap_topic_id"] is None


# ===========================================================================
# NHÓM 3: DIAGNOSTIC TEST, MINI-CHECK LIÊN MÔN & SNAPSHOT E2E (4 CASES)
# ===========================================================================
def test_21_diagnostic_test_builder_16_questions_stratified_in_topological_order(test_db):
    """Đề Diagnostic Test khóa PY-BASIC rút đúng 16 câu (8 LT + 8 Code) sắp xếp tăng dần theo thứ tự Topo T1->T2->T3->T4."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").first()
        diag = build_diagnostic_test(db, course_id=course.id)
        assert 12 <= diag["total_questions"] <= 16
        assert diag["total_questions"] == 16
        assert diag["theory_count"] == 8
        assert diag["code_count"] == 8

        topic_codes_in_order = [tb["topic_code"] for tb in diag["topic_breakdown"]]
        assert topic_codes_in_order == ["T1", "T2", "T3", "T4"]

        topics_map = {t.id: t.code for t in diag["ordered_topics"]}
        question_topic_sequence = [topics_map[q.topic_id] for q in diag["questions"]]
        assert question_topic_sequence == ["T1"] * 4 + ["T2"] * 4 + ["T3"] * 4 + ["T4"] * 4
    finally:
        db.close()


def test_22_diagnostic_test_e2e_http_creates_snapshots_marks_enrollment_and_detects_root_gap(client, test_db):
    """
    Luồng HTTP End-to-End cho Diagnostic Test:
    - Sinh viên giả lập mất gốc ở T1 (sai hết T1), làm đúng T2 & T3, và sai hết T4.
    - Hệ thống lưu `AssessmentAttempt(mode='diagnostic')`, bật `diagnostic_completed=True`,
      lưu 4 bản chụp `MasterySnapshot` và chỉ chính xác T4 bị `root_gap` bắt nguồn từ T1!
    """
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").first()
        course_id = course.id
        topics_by_id = {t.id: t.code for t in db.query(Topic).filter(Topic.course_id == course_id).all()}
        questions = (
            db.query(Question)
            .filter(Question.topic_id.in_(list(topics_by_id.keys())))
            .all()
        )
        form_payload = {}
        for q in questions:
            t_code = topics_by_id[q.topic_id]
            if t_code in ("T1", "T4"):
                form_payload[f"q_{q.id}"] = "__WRONG__"
            else:
                form_payload[f"q_{q.id}"] = q.correct_answer.split("||")[0].strip()
    finally:
        db.close()

    _login(client, "student", "student123")

    get_res = client.get(f"/courses/{course_id}/diagnostic")
    assert get_res.status_code == 200
    assert "Diagnostic Test Đầu khóa" in get_res.text

    post_res = client.post(f"/courses/{course_id}/diagnostic", data=form_payload)
    assert post_res.status_code == 200
    assert "Root Gap" in post_res.text
    assert "T1" in post_res.text

    api_res = client.get(f"/api/courses/{course_id}/mastery-profile")
    assert api_res.status_code == 200
    profile_json = api_res.json()
    assert profile_json["diagnostic_completed"] is True
    topics_api = {item["code"]: item for item in profile_json["topics"]}
    assert topics_api["T1"]["mastery"]["mastery_status"] == "weak"
    assert topics_api["T1"]["gap"]["is_root_gap_source"] is True
    assert topics_api["T4"]["gap"]["gap_type"] == "root_gap"
    assert topics_api["T4"]["root_gap_topic"]["code"] == "T1"

    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").first()
        enr = (
            db.query(CourseEnrollment)
            .filter(CourseEnrollment.student_id == student.id, CourseEnrollment.course_id == course_id)
            .first()
        )
        assert enr is not None and enr.diagnostic_completed is True

        diag_attempt = (
            db.query(AssessmentAttempt)
            .filter(AssessmentAttempt.student_id == student.id, AssessmentAttempt.mode == "diagnostic")
            .first()
        )
        assert diag_attempt is not None
        assert diag_attempt.total_items == 16

        snaps = db.query(MasterySnapshot).filter(MasterySnapshot.attempt_id == diag_attempt.id).all()
        assert len(snaps) == 4
    finally:
        db.close()


def test_23_cross_course_mini_check_e2e_from_oop_o1_to_basic_t4(client, test_db):
    """
    Truy vết tiên quyết LIÊN MÔN (`PY-BASIC:T4 -> PY-OOP:O1`):
    1. Sinh viên vào thẳng khóa `PY-OOP`, làm sai Topic Quiz chủ đề `O1` trong khi `PY-BASIC:T4` chưa kiểm tra (C=0 < 0.50).
    2. Hệ thống phát hiện cha trực tiếp liên môn `PY-BASIC:T4` thiếu dữ liệu => đề xuất làm `Mini-Check 4 câu` tại `T4`.
    3. Sinh viên làm bài Mini-Check tại `T4` và bị điểm thấp => C(T4) tăng lên 0.5333 >= 0.50, đồng thời bản chụp của `O1`
       tự động cập nhật từ `local_gap` sang `root_gap` trỏ đúng về `PY-BASIC:T4`!
    """
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        basic_course = db.query(Course).filter(Course.code == "PY-BASIC").first()
        oop_course = db.query(Course).filter(Course.code == "PY-OOP").first()
        t4 = db.query(Topic).filter(Topic.course_id == basic_course.id, Topic.code == "T4").first()
        o1 = db.query(Topic).filter(Topic.course_id == oop_course.id, Topic.code == "O1").first()
        o1_qids = [q.id for q in db.query(Question).filter(Question.topic_id == o1.id).all()]
        t4_mc_questions = build_mini_check(db, topic_id=t4.id)
        assert len(t4_mc_questions) == 4
        t4_qids = [q.id for q in t4_mc_questions]
        basic_id, oop_id, t4_id, o1_id = basic_course.id, oop_course.id, t4.id, o1.id
    finally:
        db.close()

    _login(client, "student", "student123")

    # Bước 1: Làm sai toàn bộ Topic Quiz O1
    fail_o1_payload = {f"q_{qid}": "__WRONG__" for qid in o1_qids}
    o1_res = client.post(f"/courses/{oop_id}/topics/{o1_id}/quiz", data=fail_o1_payload)
    assert o1_res.status_code == 200
    assert "Mini-Check 4 câu" in o1_res.text
    assert "PY-BASIC:T4" in o1_res.text

    # Bước 2: Mở & nộp bài Mini-Check 4 câu tại PY-BASIC:T4 với kết quả yếu (0/4)
    mc_page = client.get(f"/courses/{basic_id}/topics/{t4_id}/mini-check")
    assert mc_page.status_code == 200
    fail_t4_payload = {f"q_{qid}": "__WRONG__" for qid in t4_qids}
    mc_post = client.post(f"/courses/{basic_id}/topics/{t4_id}/mini-check", data=fail_t4_payload)
    assert mc_post.status_code == 200

    # Bước 3: Kiểm tra O1 đã tự động chuyển sang `root_gap` trỏ về `PY-BASIC:T4` cả trên API lẫn bảng `mastery_snapshots`
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").first()
        oop_profile = analyze_student_course_gaps(db, student_id=student.id, course_id=oop_id)
        o1_diag = oop_profile["topics"][o1_id]
        assert o1_diag["gap"]["gap_type"] == "root_gap"
        assert o1_diag["root_gap_topic"]["code"] == "T4"
        assert o1_diag["root_gap_topic"]["is_external"] is True

        latest_o1_snap = (
            db.query(MasterySnapshot)
            .filter(MasterySnapshot.student_id == student.id, MasterySnapshot.topic_id == o1_id)
            .order_by(MasterySnapshot.id.desc())
            .first()
        )
        assert latest_o1_snap is not None
        assert latest_o1_snap.gap_type == "root_gap"
    finally:
        db.close()


def test_24_chronological_mastery_snapshots_across_quiz_and_coding_lab_e2e(client, test_db):
    """
    Kiểm chứng chuỗi bản chụp lịch sử `MasterySnapshot` tăng tiến qua các phiên làm bài:
    Phiên 1 (Topic Quiz T1 đúng 100%) -> Phiên 2 (Nộp bài Coding Lab T1 pass 100%) => C(T1) tăng từ 0.5333 lên 0.6333.
    """
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").first()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").first()
        t1_questions = db.query(Question).filter(Question.topic_id == t1.id).all()
        ex = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()
        quiz_payload = {f"q_{q.id}": q.correct_answer.split("||")[0].strip() for q in t1_questions}
        exec_results = simulate_worker_execution(ex.solution_code, ex.test_cases)
        course_id, t1_id, ex_id, sol_code = course.id, t1.id, ex.id, ex.solution_code
    finally:
        db.close()

    _login(client, "student", "student123")

    res_quiz = client.post(f"/courses/{course_id}/topics/{t1_id}/quiz", data=quiz_payload)
    assert res_quiz.status_code == 200

    res_code = client.post(
        f"/api/coding/{ex_id}/submit",
        json={"code": sol_code, "execution_results": exec_results},
    )
    assert res_code.status_code == 200
    snap_json = res_code.json()["mastery_snapshot"]
    assert snap_json is not None
    assert snap_json["theory_m"] == 100.0
    assert snap_json["code_m"] == 100.0
    assert snap_json["confidence_c"] == 1.0
    assert snap_json["effective_m"] == 100.0

    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").first()
        snaps = (
            db.query(MasterySnapshot)
            .filter(MasterySnapshot.student_id == student.id, MasterySnapshot.topic_id == t1_id)
            .order_by(MasterySnapshot.id.asc())
            .all()
        )
        assert len(snaps) == 2
        assert snaps[1].confidence_c > snaps[0].confidence_c
        assert snaps[1].effective_m > snaps[0].effective_m
    finally:
        db.close()
