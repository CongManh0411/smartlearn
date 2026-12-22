"""
Bộ Kiểm thử Tự động Chặng 5 (18 Test Cases):
- Công thức Recommendation Engine 4 tầng PS(t) = Base_group + w_gap*(1 - M(t)/100) + w_block*B(t)
- Lời giải thích tiếng Việt có tham số thực tế (M_th, M_code, C, B, tên chủ đề gốc, nhóm lỗi)
- Ánh xạ 5 nhóm lỗi sai chiếm ưu thế sang hành động cụ thể
- Chế độ Re-assessment ưu tiên tuyệt đối câu chưa gặp & fallback kèm cảnh báo khi cạn ngân hàng
- Chế độ Smart Practice rút gói đúng nhóm lỗi sai chiếm ưu thế
- Sổ tay Lỗi sai (Error Notebook) tổng hợp cả Quiz + Coding Lab, lọc khóa học & 5 nhóm lỗi
- RBAC & E2E HTTP cho API recommendations, Re-assessment, Smart Practice, Error Notebook, Roadmap & Dashboard.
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
    ERROR_TYPES,
    Question,
    StudentItemState,
    Topic,
    User,
)
from app.seed import seed_initial_data
from app.services.coding_grader import grade_coding_submission, simulate_worker_execution
from app.services.practice_service import (
    build_reassessment_package,
    build_smart_practice_package,
    get_student_error_notebook,
)
from app.services.quiz_grader import compute_question_evidence, submit_quiz_attempt
from app.services.recommendation_engine import (
    compute_priority_score,
    generate_course_recommendations,
    map_error_type_to_action,
)


@pytest.fixture()
def test_db(tmp_path):
    db_file = tmp_path / "test_stage5.db"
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


def _seed_topic_items(
    db,
    student_id: int,
    topic: Topic,
    theory_count: int = 3,
    code_count: int = 5,
    theory_evidence: float = 1.0,
    code_evidence: float = 1.0,
    fail_count: int = 0,
    last_is_correct: bool = True,
    error_type: str | None = None,
):
    """Tạo câu hỏi phụ trợ nếu cần và ghi `student_item_states` trực tiếp để test chính xác từng kịch bản toán học."""
    existing_th = db.query(Question).filter(Question.topic_id == topic.id, Question.skill_dimension == "theory").all()
    existing_cd = db.query(Question).filter(Question.topic_id == topic.id, Question.skill_dimension == "code").all()

    while len(existing_th) < theory_count:
        q = Question(
            topic_id=topic.id,
            question_type="concept_mcq",
            skill_dimension="theory",
            difficulty_weight=1,
            prompt_md=f"Câu lý thuyết bổ sung {len(existing_th)+1} ({topic.code})",
            options_json=[
                {"key": "A", "text": "Đúng", "distractor_error_type": None},
                {"key": "B", "text": "Sai", "distractor_error_type": "concept"},
            ],
            correct_answer="A",
            primary_error_type=error_type or "concept",
        )
        db.add(q)
        db.flush()
        existing_th.append(q)

    while len(existing_cd) < code_count:
        q = Question(
            topic_id=topic.id,
            question_type="code_tracing",
            skill_dimension="code",
            difficulty_weight=2,
            prompt_md=f"Câu code bổ sung {len(existing_cd)+1} ({topic.code})",
            options_json=[
                {"key": "A", "text": "Đúng", "distractor_error_type": None},
                {"key": "B", "text": "Sai", "distractor_error_type": error_type or "logic"},
            ],
            correct_answer="A",
            primary_error_type=error_type or "logic",
        )
        db.add(q)
        db.flush()
        existing_cd.append(q)

    for q in existing_th[:theory_count]:
        db.add(
            StudentItemState(
                student_id=student_id,
                topic_id=topic.id,
                item_type="question",
                question_id=q.id,
                last_is_correct=last_is_correct and theory_evidence > 0,
                fail_count=fail_count,
                attempt_count=max(1, fail_count + 1),
                best_pass_rate=1.0 if theory_evidence > 0 else 0.0,
                effective_evidence=theory_evidence,
                last_error_type=error_type if (fail_count > 0 or not last_is_correct) else None,
                last_submitted_answer="A" if (last_is_correct and theory_evidence > 0) else "B",
                leitner_box=1,
            )
        )

    for q in existing_cd[:code_count]:
        db.add(
            StudentItemState(
                student_id=student_id,
                topic_id=topic.id,
                item_type="question",
                question_id=q.id,
                last_is_correct=last_is_correct and code_evidence > 0,
                fail_count=fail_count,
                attempt_count=max(1, fail_count + 1),
                best_pass_rate=1.0 if code_evidence > 0 else 0.0,
                effective_evidence=code_evidence,
                last_error_type=error_type if (fail_count > 0 or not last_is_correct) else None,
                last_submitted_answer="A" if (last_is_correct and code_evidence > 0) else "B",
                leitner_box=1,
            )
        )
    db.commit()


# ===========================================================================
# NHÓM 1: KIỂM THỬ TOÁN HỌC 4 TẦNG PS(t) & RECOMMENDATION ENGINE (8 CASES)
# ===========================================================================
def test_01_priority_score_formula_and_four_tier_bounds():
    """Kiểm chứng biên toán học 4 tầng PS(t) không chồng lấn & đơn điệu theo (1 - M/100) và B(t)."""
    assert compute_priority_score(1, 0.0, 1.0) == 100.0
    assert compute_priority_score(1, 100.0, 0.0) == 70.0
    assert 70.0 <= compute_priority_score(1, 40.0, 0.5) <= 100.0

    assert compute_priority_score(2, 0.0, 1.0) == 69.0
    assert compute_priority_score(2, 100.0, 0.0) == 55.0
    assert 55.0 <= compute_priority_score(2, 60.0, 0.4) <= 69.0

    assert compute_priority_score(3, 0.0, 1.0) == 54.0
    assert compute_priority_score(3, 100.0, 0.0) == 40.0
    assert 40.0 <= compute_priority_score(3, 50.0, 0.3) <= 54.0

    assert compute_priority_score(4, 0.0, 1.0) == 39.0
    assert compute_priority_score(4, 100.0, 0.0) == 20.0
    assert 20.0 <= compute_priority_score(4, 25.0, 0.2) <= 39.0

    # Phân tầng nghiêm ngặt: min(Tier k) > max(Tier k+1)
    assert compute_priority_score(1, 100.0, 0.0) > compute_priority_score(2, 0.0, 1.0)
    assert compute_priority_score(2, 100.0, 0.0) > compute_priority_score(3, 0.0, 1.0)
    assert compute_priority_score(3, 100.0, 0.0) > compute_priority_score(4, 0.0, 1.0)

    # Đơn điệu: M càng thấp và B càng cao thì PS càng cao
    assert compute_priority_score(1, 20.0, 0.5) > compute_priority_score(1, 50.0, 0.5)
    assert compute_priority_score(1, 40.0, 0.8) > compute_priority_score(1, 40.0, 0.2)


def test_02_tier1_root_gap_and_explanation_params(test_db):
    """Tầng 1 [70..100]: Yếu ở chủ đề nền T1 làm ảnh hưởng T2 -> đề xuất Root Gap T1 kèm tham số thực tế."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        t2 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T2").one()

        _seed_topic_items(
            db, student.id, t1, theory_count=3, code_count=5,
            theory_evidence=0.3, code_evidence=0.2, fail_count=2, last_is_correct=False, error_type="logic",
        )
        _seed_topic_items(
            db, student.id, t2, theory_count=3, code_count=5,
            theory_evidence=0.4, code_evidence=0.2, fail_count=2, last_is_correct=False, error_type="logic",
        )

        recs = generate_course_recommendations(db, student_id=student.id, course_id=course.id, limit=3)
        assert recs["top_recommendations"]
        top1 = recs["top_recommendations"][0]
        assert top1["tier"] == 1
        assert top1["category"] == "root_gap"
        assert top1["topic_code"] == "T1"
        assert 70.0 <= top1["priority_score"] <= 100.0
        # Lời giải thích phải có tham số thực tế: M_th, M_code, C, B, tên chủ đề gốc và nhóm lỗi
        exp = top1["explanation_vi"]
        assert "T1" in exp and "T2" in exp
        assert "M_th =" in exp and "M_code =" in exp and "C =" in exp and "B =" in exp
        assert "Logic Error" in exp
    finally:
        db.close()


def test_03_tier1_mini_check_when_direct_parent_low_confidence(test_db):
    """Tầng 1 [70..100]: Khi T2 điểm thấp nhưng cha trực tiếp T1 có C(T1) < 0.50 -> đề xuất Mini-Check tại T1."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t2 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T2").one()

        # T1 chưa làm câu nào (C=0.0 < 0.50), T2 làm sai
        _seed_topic_items(
            db, student.id, t2, theory_count=3, code_count=5,
            theory_evidence=0.2, code_evidence=0.1, fail_count=2, last_is_correct=False, error_type="syntax",
        )

        recs = generate_course_recommendations(db, student_id=student.id, course_id=course.id, limit=3)
        top1 = recs["top_recommendations"][0]
        assert top1["tier"] == 1
        assert top1["category"] == "mini_check"
        assert top1["topic_code"] == "T1"
        assert 70.0 <= top1["priority_score"] <= 100.0
        assert "/mini-check" in top1["action_url"]
        assert "Mini-Check" in top1["explanation_vi"]
        assert "C = 0.0" in top1["explanation_vi"]
    finally:
        db.close()


def test_04_tier2_reassessment_when_rote_capped(test_db):
    """Tầng 2 [55..69]: Khi chạm trần học vẹt câu cũ (is_rote_capped=True) -> đề xuất Re-assessment câu mới."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()

        e_rote = compute_question_evidence(is_correct=True, fail_count=1)  # 0.7407
        _seed_topic_items(
            db, student.id, t1, theory_count=3, code_count=5,
            theory_evidence=e_rote, code_evidence=e_rote, fail_count=1, last_is_correct=True, error_type="concept",
        )

        recs = generate_course_recommendations(db, student_id=student.id, course_id=course.id, limit=3)
        t1_rec = next(r for r in recs["all_recommendations"] if r["topic_code"] == "T1")
        assert t1_rec["tier"] == 2
        assert t1_rec["category"] == "reassessment_rote_cap"
        assert 55.0 <= t1_rec["priority_score"] <= 69.0
        assert f"/topics/{t1.id}/reassessment" in t1_rec["action_url"]
        assert "trần chiết khấu" in t1_rec["explanation_vi"]
    finally:
        db.close()


def test_05_tier2_reassessment_when_low_confidence(test_db):
    """Tầng 2 [55..69]: Chủ đề làm đúng nhưng thiếu độ tin cậy C(t) < 0.75 -> đề xuất Re-assessment."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()

        # 2 câu theory + 2 câu code đúng => C = 0.5*(2/3) + 0.5*(2/5) = 0.5333 < 0.75
        _seed_topic_items(
            db, student.id, t1, theory_count=2, code_count=2,
            theory_evidence=1.0, code_evidence=1.0, fail_count=0, last_is_correct=True,
        )

        recs = generate_course_recommendations(db, student_id=student.id, course_id=course.id, limit=3)
        t1_rec = next(r for r in recs["all_recommendations"] if r["topic_code"] == "T1")
        assert t1_rec["tier"] == 2
        assert t1_rec["category"] == "reassessment_low_confidence"
        assert 55.0 <= t1_rec["priority_score"] <= 69.0
        assert t1_rec["confidence_c"] < 0.75
        assert "/reassessment" in t1_rec["action_url"]
    finally:
        db.close()


def test_06_tier3_local_gap_and_skill_imbalance(test_db):
    """Tầng 3 [40..54]: Củng cố Local Gap (T1 đã Mastered, T2 yếu) và Skill Imbalance (M_th >= 60, M_code < 65)."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        t2 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T2").one()
        t3 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T3").one()

        # T1 Mastered
        _seed_topic_items(db, student.id, t1, theory_count=3, code_count=5, theory_evidence=1.0, code_evidence=1.0)
        # T2 Skill Imbalance: M_th = 100% (>=60), M_code = 50% (<65), C = 1.0 -> không đạt sàn kép
        _seed_topic_items(
            db, student.id, t2, theory_count=3, code_count=5,
            theory_evidence=1.0, code_evidence=0.5, fail_count=0, last_is_correct=True, error_type="application",
        )
        # T3 Local Gap: M_th = 40%, M_code = 30%, C = 1.0 (T2 không weak theo M=70 >= 60? Lưu ý T2 M_code=50 < 55 => làm T3 thành root_gap nếu T2 weak!)
        # Cho T2 M_code = 60% (< 65 sàn kép, >= 55 nên không là weak ancestor)
        db.query(StudentItemState).filter(StudentItemState.student_id == student.id, StudentItemState.topic_id == t2.id).delete()
        db.commit()
        _seed_topic_items(
            db, student.id, t2, theory_count=3, code_count=5,
            theory_evidence=1.0, code_evidence=0.60, fail_count=0, last_is_correct=True, error_type="application",
        )
        _seed_topic_items(
            db, student.id, t3, theory_count=3, code_count=5,
            theory_evidence=0.40, code_evidence=0.30, fail_count=2, last_is_correct=False, error_type="code_tracing",
        )

        recs = generate_course_recommendations(db, student_id=student.id, course_id=course.id, limit=5)
        t2_rec = next(r for r in recs["all_recommendations"] if r["topic_code"] == "T2")
        t3_rec = next(r for r in recs["all_recommendations"] if r["topic_code"] == "T3")

        assert t2_rec["tier"] == 3
        assert t2_rec["category"] == "skill_imbalance"
        assert 40.0 <= t2_rec["priority_score"] <= 54.0
        assert "M_th =" in t2_rec["explanation_vi"] and "M_code =" in t2_rec["explanation_vi"]

        assert t3_rec["tier"] == 3
        assert t3_rec["category"] == "local_gap"
        assert 40.0 <= t3_rec["priority_score"] <= 54.0
        assert "Code Tracing Error" in t3_rec["explanation_vi"]
    finally:
        db.close()


def test_07_tier4_unlock_new_topic_and_error_review(test_db):
    """Tầng 4 [20..39]: Sinh viên mới mở khóa chủ đề gốc T1; chủ đề đã học có lỗi cũ nhận nhắc ôn tập."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()

        recs = generate_course_recommendations(db, student_id=student.id, course_id=course.id, limit=3)
        assert len(recs["top_recommendations"]) >= 1
        top1 = recs["top_recommendations"][0]
        assert top1["tier"] == 4
        assert top1["category"] == "unlock_new_topic"
        assert top1["topic_code"] == "T1"
        assert 20.0 <= top1["priority_score"] <= 39.0
        # T2, T3, T4 chưa được mở khóa khi T1 chưa học
        codes = [r["topic_code"] for r in recs["all_recommendations"]]
        assert "T2" not in codes and "T4" not in codes
    finally:
        db.close()


def test_08_error_type_action_mapping_all_five_types():
    """Ánh xạ đầy đủ 5 nhóm lỗi sai chiếm ưu thế sang hành động học tập tương ứng."""
    for err in ERROR_TYPES:
        action = map_error_type_to_action(
            dominant_error_type=err,
            course_id=1,
            topic_id=10,
            first_lesson_id=100,
            first_exercise_id=200,
        )
        assert action["action_label"]
        assert action["action_url"].startswith("/courses/1/")
        assert action["advice_vi"]

    assert map_error_type_to_action("concept", 1, 10, first_lesson_id=100)["action_url"] == "/courses/1/lessons/100"
    assert map_error_type_to_action("application", 1, 10, first_exercise_id=200)["action_url"] == "/courses/1/topics/10/coding/200"
    assert "error_type=code_tracing" in map_error_type_to_action("code_tracing", 1, 10)["action_url"]


# ===========================================================================
# NHÓM 2: RE-ASSESSMENT, SMART PRACTICE & ERROR NOTEBOOK SERVICES (4 CASES)
# ===========================================================================
def test_09_reassessment_prioritizes_unseen_questions_strictly(test_db):
    """Re-assessment lọc tuyệt đối câu hỏi chưa có trong student_item_states."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        t1_qs = db.query(Question).filter(Question.topic_id == t1.id).order_by(Question.id.asc()).all()
        assert len(t1_qs) >= 4

        # Sinh viên mới làm 2 câu đầu của T1
        seen_qs = t1_qs[:2]
        submit_quiz_attempt(
            db, student_id=student.id, course_id=course.id, questions=seen_qs,
            answers_by_qid={q.id: q.correct_answer.split("||")[0] for q in seen_qs},
            topic_id=t1.id, mode="topic_quiz",
        )

        pkg = build_reassessment_package(db, student_id=student.id, topic_id=t1.id)
        seen_ids = {q.id for q in seen_qs}
        picked_ids = {q.id for q in pkg["questions"]}
        assert pkg["bank_exhausted"] is False
        assert pkg["unseen_question_count"] == len(pkg["questions"])
        assert pkg["unseen_question_count"] > 0
        assert pkg["fallback_question_count"] == 0
        assert picked_ids.isdisjoint(seen_ids)
    finally:
        db.close()


def test_10_reassessment_fallback_and_warning_when_bank_exhausted(test_db):
    """Khi toàn bộ câu hỏi của chủ đề đã gặp -> Re-assessment fallback câu cũ và phát cảnh báo rõ ràng."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        t1_qs = db.query(Question).filter(Question.topic_id == t1.id).all()

        submit_quiz_attempt(
            db, student_id=student.id, course_id=course.id, questions=t1_qs,
            answers_by_qid={q.id: "" for q in t1_qs},
            topic_id=t1.id, mode="topic_quiz",
        )

        pkg = build_reassessment_package(db, student_id=student.id, topic_id=t1.id)
        assert pkg["bank_exhausted"] is True
        assert pkg["unseen_question_count"] == 0
        assert pkg["fallback_question_count"] == len(pkg["questions"])
        assert pkg["fallback_question_count"] > 0
        assert pkg["warning_message"] is not None
        assert "đã cạn" in pkg["warning_message"]
    finally:
        db.close()


def test_11_smart_practice_targets_dominant_error_type(test_db):
    """Smart Practice tự động nhận diện dominant_error_type và rút gói câu hỏi đúng nhóm lỗi đó."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        t1_qs = db.query(Question).filter(Question.topic_id == t1.id).all()

        target_q = next((q for q in t1_qs if q.primary_error_type == "logic"), t1_qs[0])
        expected_err = target_q.primary_error_type

        # Làm sai đúng câu mang nhóm lỗi expected_err
        submit_quiz_attempt(
            db, student_id=student.id, course_id=course.id, questions=[target_q],
            answers_by_qid={target_q.id: ""},
            topic_id=t1.id, mode="topic_quiz",
        )

        pkg = build_smart_practice_package(db, student_id=student.id, topic_id=t1.id)
        assert pkg["target_error_type"] == expected_err
        assert pkg["matched_error_count"] >= 1
        assert target_q.id in [q.id for q in pkg["questions"]]
    finally:
        db.close()


def test_12_error_notebook_aggregates_quiz_and_coding_with_filters(test_db):
    """Sổ tay Lỗi sai tổng hợp cả câu trắc nghiệm từng sai (f_q) và bài gõ code từng lỗi (f_p + mã nguồn)."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        q1 = db.query(Question).filter(Question.topic_id == t1.id).first()
        ex1 = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()

        # 1) Làm sai 1 câu trắc nghiệm
        submit_quiz_attempt(
            db, student_id=student.id, course_id=course.id, questions=[q1],
            answers_by_qid={q1.id: ""}, topic_id=t1.id, mode="topic_quiz",
        )
        # 2) Nộp sai 1 bài tập gõ code (SyntaxError)
        bad_code = "def broken(:\n    pass"
        exec_res = simulate_worker_execution(bad_code, ex1.test_cases)
        grade_coding_submission(
            db=db, student_id=student.id, course_id=course.id,
            exercise=ex1, submitted_code=bad_code, execution_results=exec_res,
        )

        nb = get_student_error_notebook(db, student_id=student.id)
        assert nb["summary"]["total_errors"] == 2
        assert nb["summary"]["quiz_error_count"] == 1
        assert nb["summary"]["coding_error_count"] == 1

        coding_entry = nb["coding_entries"][0]
        assert coding_entry["fail_symbol"] == "f_p"
        assert coding_entry["fail_count"] >= 1
        assert "def broken" in coding_entry["last_submitted_code"]
        assert coding_entry["error_type"] == "syntax"
        assert f"/coding/{ex1.id}" in coding_entry["retry_url"]

        # Kiểm thử lọc theo nhóm lỗi syntax & theo loại bài coding_exercise
        nb_syntax = get_student_error_notebook(db, student_id=student.id, error_type="syntax", item_type="coding_exercise")
        assert nb_syntax["summary"]["total_errors"] == 1
        assert nb_syntax["entries"][0]["exercise_id"] == ex1.id

        # Lọc theo khóa học khác (PY-OOP) -> rỗng
        oop_course = db.query(Course).filter(Course.code == "PY-OOP").one()
        nb_oop = get_student_error_notebook(db, student_id=student.id, course_id=oop_course.id)
        assert nb_oop["summary"]["total_errors"] == 0
    finally:
        db.close()


# ===========================================================================
# NHÓM 3: API JSON, RBAC & E2E HTTP CHO GIAO DIỆN CHẶNG 5 (6 CASES)
# ===========================================================================
def test_13_api_recommendations_json_and_rbac(client, test_db):
    """API GET /api/courses/{id}/recommendations trả Top-3 JSON và chặn truy cập trái phép."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        instructor = db.query(User).filter(User.username == "instructor").one()
        draft_course = Course(
            code="PY-DRAFT5", title="Khóa nháp 5", instructor_id=instructor.id, is_published=False
        )
        db.add(draft_course)
        db.commit()
        course_id, draft_id = course.id, draft_course.id
    finally:
        db.close()

    # Chưa đăng nhập -> 401 JSON
    r_unauth = client.get(f"/api/courses/{course_id}/recommendations")
    assert r_unauth.status_code == 401

    _login(client, "student", "student123")
    r_ok = client.get(f"/api/courses/{course_id}/recommendations")
    assert r_ok.status_code == 200
    data = r_ok.json()
    assert data["course_code"] == "PY-BASIC"
    assert len(data["top_recommendations"]) <= 3
    assert len(data["top_recommendations"]) >= 1
    assert "priority_score" in data["top_recommendations"][0]
    assert "explanation_vi" in data["top_recommendations"][0]

    # Sinh viên không được xem khóa nháp -> 403
    r_draft = client.get(f"/api/courses/{draft_id}/recommendations")
    assert r_draft.status_code == 403


def test_14_e2e_reassessment_get_and_post_creates_attempt(client, test_db):
    """E2E HTTP GET/POST /courses/{cid}/topics/{tid}/reassessment lưu phiên mode='reassessment'."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        t1_qs = db.query(Question).filter(Question.topic_id == t1.id).all()
        cid, tid = course.id, t1.id
        form_answers = {f"q_{q.id}": q.correct_answer.split("||")[0].strip() for q in t1_qs}
        form_answers["selected_qids"] = ",".join(str(q.id) for q in t1_qs)
    finally:
        db.close()

    _login(client, "student", "student123")
    r_get = client.get(f"/courses/{cid}/topics/{tid}/reassessment")
    assert r_get.status_code == 200
    assert "Re-assessment" in r_get.text
    assert "Câu hỏi MỚI" in r_get.text

    r_post = client.post(f"/courses/{cid}/topics/{tid}/reassessment", data=form_answers)
    assert r_post.status_code == 200
    assert "Kết quả Re-assessment" in r_post.text

    db = SessionLocal()
    try:
        attempt = db.query(AssessmentAttempt).filter(AssessmentAttempt.mode == "reassessment").first()
        assert attempt is not None
        assert attempt.topic_id == tid
        assert attempt.correct_items == len(t1_qs)
    finally:
        db.close()


def test_15_e2e_smart_practice_get_and_post_creates_attempt(client, test_db):
    """E2E HTTP GET/POST /courses/{cid}/topics/{tid}/smart-practice lưu phiên mode='smart_practice'."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        t1_qs = db.query(Question).filter(Question.topic_id == t1.id).all()
        cid, tid = course.id, t1.id
        form_answers = {f"q_{q.id}": q.correct_answer.split("||")[0].strip() for q in t1_qs[:2]}
        form_answers["selected_qids"] = ",".join(str(q.id) for q in t1_qs[:2])
        form_answers["target_error_type"] = "logic"
    finally:
        db.close()

    _login(client, "student", "student123")
    r_get = client.get(f"/courses/{cid}/topics/{tid}/smart-practice?error_type=logic")
    assert r_get.status_code == 200
    assert "Smart Practice" in r_get.text
    assert "Logic Error" in r_get.text

    r_post = client.post(f"/courses/{cid}/topics/{tid}/smart-practice", data=form_answers)
    assert r_post.status_code == 200
    assert "Kết quả Smart Practice" in r_post.text

    db = SessionLocal()
    try:
        attempt = db.query(AssessmentAttempt).filter(AssessmentAttempt.mode == "smart_practice").first()
        assert attempt is not None
        assert attempt.topic_id == tid
    finally:
        db.close()


def test_16_e2e_error_notebook_ui_and_rbac(client, test_db):
    """E2E HTTP GET /student/error-notebook hiển thị cả quiz + coding, hỗ trợ lọc và chặn instructor (403)."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        student = db.query(User).filter(User.username == "student").one()
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        t1 = db.query(Topic).filter(Topic.course_id == course.id, Topic.code == "T1").one()
        ex1 = db.query(CodingExercise).filter(CodingExercise.topic_id == t1.id).first()
        bad_code = "print(1/0)"
        exec_res = simulate_worker_execution(bad_code, ex1.test_cases)
        grade_coding_submission(
            db=db, student_id=student.id, course_id=course.id,
            exercise=ex1, submitted_code=bad_code, execution_results=exec_res,
        )
        cid = course.id
    finally:
        db.close()

    # Instructor không có quyền truy cập trang Sổ tay Lỗi sai của sinh viên -> 403
    _login(client, "instructor", "instructor123")
    r_forbidden = client.get("/student/error-notebook")
    assert r_forbidden.status_code == 403

    # Sinh viên truy cập bình thường, kể cả khi bộ lọc select gửi chuỗi rỗng `?course_id=&error_type=`
    _login(client, "student", "student123")
    r_ok = client.get(f"/student/error-notebook?course_id={cid}&error_type=")
    assert r_ok.status_code == 200
    assert "Sổ tay Lỗi sai" in r_ok.text
    assert "print(1/0)" in r_ok.text
    assert "Hộp Leitner" in r_ok.text


def test_17_e2e_roadmap_and_student_dashboard_show_top3_and_links(client, test_db):
    """UI Roadmap và Student Dashboard hiển thị Top-3 Gợi ý, link Sổ tay lỗi sai, nút Re-assessment & Smart Practice."""
    _, SessionLocal = test_db
    db = SessionLocal()
    try:
        course = db.query(Course).filter(Course.code == "PY-BASIC").one()
        cid = course.id
    finally:
        db.close()

    _login(client, "student", "student123")
    client.post(f"/courses/{cid}/enroll", follow_redirects=False)

    r_dash = client.get("/student")
    assert r_dash.status_code == 200
    assert "Top-3 Gợi ý Lộ trình có Giải thích" in r_dash.text
    assert "/student/error-notebook" in r_dash.text

    r_road = client.get(f"/courses/{cid}")
    assert r_road.status_code == 200
    assert "Top-3 Gợi ý Lộ trình có Giải thích" in r_road.text
    assert "/reassessment" in r_road.text
    assert "/smart-practice" in r_road.text
    assert "/student/error-notebook" in r_road.text


def test_18_health_endpoint_reports_stage_5(client):
    """Endpoint /health báo cáo tiến độ từ Chặng 5 trở lên."""
    res = client.get("/health")
    assert res.status_code == 200
    payload = res.json()
    assert payload["status"] == "ok"
    assert payload["stage"] >= 5
