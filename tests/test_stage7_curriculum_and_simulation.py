"""
Bộ kiểm thử Chặng 7 – Học liệu Mẫu Hoàn thiện 8 Chủ đề & Mô phỏng Đối chiếu Baseline.

Kiểm chứng:
1. Học liệu mẫu `database/sample_curriculum.json` import sạch qua `load_curriculum_file`:
   - 2 khóa học (`PY-BASIC`, `PY-OOP`), 8 chủ đề (`T1..T4`, `O1..O4`)
   - 16 bài giảng lý thuyết (2 bài/chủ đề), có khối mã Python mẫu
   - 72 câu hỏi trắc nghiệm (9 câu/chủ đề), đủ 4 dạng (18/dạng), đủ 3 mức độ khó (1, 2, 3), gắn đủ 5 nhóm lỗi
   - 18 bài tập gõ code (2–3 bài/chủ đề), đủ starter_code, solution_code, gợi ý 2 cấp, >= 3 Test Cases (mẫu & ẩn)
2. 100% `solution_code` của 18 bài tập gõ code pass toàn bộ Test Cases qua `coding_grader`.
3. Đồ thị tiên quyết DAG hợp lệ không chu trình và giữ nguyên cạnh liên môn `PY-BASIC:T4 -> PY-OOP:O1`.
4. `scripts/simulate_baseline.py` tái lập 100% với seed=42, xuất 2 file báo cáo và SmartLearn vượt trội
   Baseline rõ rệt trên cả 4 chỉ số (`Root-Gap Recall`, `False Mastery Rate`, `Repeat-Inflation Error`,
   `Redundant Step Reduction`).
"""

from __future__ import annotations

import json
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base
from app.models import (
    CodingExercise,
    Course,
    ERROR_TYPES,
    Lesson,
    QUESTION_TYPES,
    Question,
    Topic,
    TopicPrerequisite,
    User,
)
from app.services.coding_grader import grade_coding_submission, simulate_worker_execution
from app.services.dag_validator import topological_sort, validate_dag
from app.services.json_importer import load_curriculum_file
from scripts.simulate_baseline import (
    JSON_OUT_PATH,
    MD_OUT_PATH,
    MULTI_SEEDS,
    SEED,
    export_reports,
    run_multi_seed_stability,
    run_simulation,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
CURRICULUM_PATH = ROOT_DIR / "database" / "sample_curriculum.json"


def _make_memory_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    instructor = User(
        username="stage7_test_inst",
        email="stage7_test_inst@smartlearn.edu.vn",
        password_hash="hash",
        full_name="Stage 7 Instructor",
        role="instructor",
    )
    student = User(
        username="stage7_test_stu",
        email="stage7_test_stu@smartlearn.edu.vn",
        password_hash="hash",
        full_name="Stage 7 Student",
        role="student",
    )
    db.add_all([instructor, student])
    db.commit()
    return engine, db, instructor, student


def test_stage7_curriculum_counts_schema_and_dag():
    engine, db, instructor, _ = _make_memory_session()
    try:
        load_curriculum_file(db, CURRICULUM_PATH, instructor_id=instructor.id)

        courses = {c.code: c for c in db.query(Course).all()}
        assert set(courses.keys()) == {"PY-BASIC", "PY-OOP"}

        topics = db.query(Topic).all()
        assert len(topics) == 8
        topic_by_code = {t.code: t for t in topics}
        assert set(topic_by_code.keys()) == {"T1", "T2", "T3", "T4", "O1", "O2", "O3", "O4"}

        # 1. Bài giảng: đủ 16 bài (2 bài/chủ đề) có khối code Python
        lessons = db.query(Lesson).all()
        assert len(lessons) == 16
        for t in topics:
            t_lessons = [l for l in lessons if l.topic_id == t.id]
            assert len(t_lessons) == 2, f"Topic {t.code} cần đủ 2 bài giảng"
            for l in t_lessons:
                assert "```python" in (l.content_md or ""), f"Bài giảng '{l.title}' thiếu khối code Python"

        # 2. Câu hỏi: đủ 72 câu (9 câu/chủ đề), phân bổ đều 4 dạng, đủ 3 mức difficulty_weight & 5 nhóm lỗi
        questions = db.query(Question).all()
        assert len(questions) == 72
        type_counts = {qt: 0 for qt in QUESTION_TYPES}
        seen_error_types: set[str] = set()
        for t in topics:
            t_qs = [q for q in questions if q.topic_id == t.id]
            assert len(t_qs) == 9, f"Topic {t.code} cần 9 câu hỏi, hiện có {len(t_qs)}"
            weights = {q.difficulty_weight for q in t_qs}
            assert weights == {1, 2, 3}, f"Topic {t.code} thiếu mức độ khó: {weights}"
            t_types = {q.question_type for q in t_qs}
            assert t_types == set(QUESTION_TYPES), f"Topic {t.code} thiếu dạng câu hỏi: {t_types}"
            for q in t_qs:
                type_counts[q.question_type] += 1
                assert q.primary_error_type in ERROR_TYPES
                seen_error_types.add(q.primary_error_type)
                if q.question_type != "fill_in_code":
                    assert isinstance(q.options_json, list) and len(q.options_json) >= 4
                    wrong_opts = [o for o in q.options_json if o.get("key") != q.correct_answer]
                    for opt in wrong_opts:
                        assert opt.get("distractor_error_type") in ERROR_TYPES
                        seen_error_types.add(opt["distractor_error_type"])
        assert all(cnt == 18 for cnt in type_counts.values()), f"Phân bổ 4 dạng không đều: {type_counts}"
        assert seen_error_types == set(ERROR_TYPES)

        # 3. Bài tập gõ code: 18 bài (2-3 bài/chủ đề), đủ starter/solution/hints và >= 3 Test Cases (mẫu & ẩn)
        exercises = db.query(CodingExercise).all()
        assert len(exercises) == 18
        for t in topics:
            t_exs = [e for e in exercises if e.topic_id == t.id]
            assert 2 <= len(t_exs) <= 3, f"Topic {t.code} cần 2-3 bài code, hiện có {len(t_exs)}"
            for ex in t_exs:
                assert ex.starter_code and ex.solution_code
                assert ex.hint_level_1 and ex.hint_level_2
                assert len(ex.test_cases) >= 3, f"Bài '{ex.title}' cần tối thiểu 3 Test Cases"
                assert any(not tc.is_hidden for tc in ex.test_cases)
                assert any(tc.is_hidden for tc in ex.test_cases)

        # 4. Kiểm tra DAG không chu trình và giữ cạnh liên môn T4 -> O1
        edges = [(r.prerequisite_topic_id, r.topic_id) for r in db.query(TopicPrerequisite).all()]
        node_ids = [t.id for t in topics]
        is_valid, cycle_path, err = validate_dag(nodes=node_ids, edges=edges)
        assert is_valid is True, f"DAG không hợp lệ: {err}"
        assert cycle_path is None
        topo_order = topological_sort(nodes=node_ids, edges=edges)
        assert len(topo_order) == 8
        assert (topic_by_code["T4"].id, topic_by_code["O1"].id) in edges
    finally:
        db.close()
        engine.dispose()


def test_stage7_all_18_coding_solutions_pass_grader():
    engine, db, instructor, student = _make_memory_session()
    try:
        load_curriculum_file(db, CURRICULUM_PATH, instructor_id=instructor.id)
        exercises = db.query(CodingExercise).order_by(CodingExercise.id.asc()).all()
        assert len(exercises) == 18

        for ex in exercises:
            topic = db.get(Topic, ex.topic_id)
            exec_results = simulate_worker_execution(
                code=ex.solution_code,
                test_cases=ex.test_cases,
                time_limit_sec=float(ex.time_limit_sec or 3),
            )
            grade = grade_coding_submission(
                db=db,
                student_id=student.id,
                course_id=topic.course_id,
                exercise=ex,
                submitted_code=ex.solution_code,
                execution_results=exec_results,
                record_attempt=True,
            )
            assert grade["all_passed"] is True, (
                f"Lời giải mẫu '{ex.title}' ({topic.code}) fail: "
                f"{grade['passed_count']}/{grade['total_count']}"
            )
            assert grade["effective_evidence"] == 1.0
    finally:
        db.close()
        engine.dispose()


def test_stage7_baseline_simulation_reproducible_and_superior():
    res1 = run_simulation(seed=SEED)
    res2 = run_simulation(seed=SEED)
    assert res1 == res2, "Mô phỏng với cùng seed=42 phải tái lập 100%"
    assert res1["total_students"] == 75
    assert res1["num_groups"] == 5
    assert res1["students_per_group"] == 15
    assert res1["heuristic_blame_cutoff"] == 75.0

    stability = run_multi_seed_stability(MULTI_SEEDS)
    assert stability["num_seeds"] == 30

    export_reports(res1, multi_seed=stability)
    assert JSON_OUT_PATH.exists()
    assert MD_OUT_PATH.exists()
    saved_json = json.loads(JSON_OUT_PATH.read_text(encoding="utf-8"))
    assert saved_json["metrics"] == res1["metrics"]
    assert saved_json["multi_seed_stability"]["num_seeds"] == 30
    md_text = MD_OUT_PATH.read_text(encoding="utf-8")
    assert "Heuristic Baseline" in md_text
    assert "Local-Gap Specificity" in md_text
    assert "Diagnostic Fast-Unlock" in md_text
    assert "Giới hạn Thực nghiệm" in md_text
    assert "điểm %" in md_text

    m = res1["metrics"]
    # 1. Độ nhạy truy vết lỗ hổng gốc (Root-Gap Recall - P1)
    assert m["root_gap_recall"]["smartlearn"] >= 75.0
    assert m["root_gap_recall"]["smartlearn"] > m["root_gap_recall"]["linear_baseline"] + 50.0
    assert m["root_gap_recall"]["smartlearn"] > m["root_gap_recall"]["heuristic_baseline"] + 25.0

    # 2. Độ đặc hiệu khoanh vùng lỗ hổng cục bộ với ngưỡng công bằng 75% (Local-Gap Specificity - P5)
    assert m["local_gap_specificity"]["smartlearn"] >= 85.0
    assert m["local_gap_specificity"]["smartlearn"] > m["local_gap_specificity"]["heuristic_baseline"] + 30.0

    # 3. Chặn thành thạo ảo (False Mastery Rate - P1, P2, P4 dưới Hidden Test Cases)
    assert m["false_mastery_rate"]["smartlearn"] <= 8.0
    assert m["false_mastery_rate"]["smartlearn"] < m["false_mastery_rate"]["baseline"] - 35.0

    # 4. Chống thổi phồng điểm học vẹt (Repeat-Inflation Error - P4)
    assert m["repeat_inflation_error"]["smartlearn"] < m["repeat_inflation_error"]["baseline"] - 20.0

    # 5. Mở khóa sớm 2 pha cho nhóm nền tảng tốt (P3 Pha 1 Diagnostic 16 câu & Pha 2 Full Mastered)
    assert m["diagnostic_fast_unlock"]["smartlearn"] >= 70.0
    assert m["diagnostic_fast_unlock"]["smartlearn"] > m["diagnostic_fast_unlock"]["linear_baseline"] + 65.0
    assert m["redundant_step_reduction"]["smartlearn"] >= 80.0
    assert m["redundant_step_reduction"]["smartlearn"] > m["redundant_step_reduction"]["linear_baseline"] + 75.0

    # 6. Kiểm chứng độ ổn định qua 30 seeds độc lập (Mean ± Std)
    ms = stability["metrics"]
    assert ms["root_gap_recall"]["smartlearn"]["mean"] > ms["root_gap_recall"]["heuristic_baseline"]["mean"] + 30.0
    assert ms["local_gap_specificity"]["smartlearn"]["mean"] > ms["local_gap_specificity"]["heuristic_baseline"]["mean"] + 35.0
    assert ms["false_mastery_rate"]["smartlearn"]["mean"] <= 6.0
    assert ms["false_mastery_rate"]["smartlearn"]["mean"] < ms["false_mastery_rate"]["linear_baseline"]["mean"] - 35.0
    assert ms["diagnostic_fast_unlock"]["smartlearn"]["mean"] >= 70.0
    assert ms["redundant_step_reduction"]["smartlearn"]["mean"] >= 80.0
