"""
Kiểm thử toàn diện bộ giáo án 6 Lớp Python -> Data Science & Machine Learning (PY-G1 .. PY-G6)
đưa vào SmartLearn theo chuẩn Phương án B nâng cao.
"""

from __future__ import annotations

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
from app.services.coding_grader import (
    detect_imported_modules,
    grade_coding_submission,
    simulate_worker_execution,
)
from app.services.dag_validator import topological_sort, validate_dag
from app.services.json_importer import load_curriculum_file

ROOT_DIR = Path(__file__).resolve().parent.parent
ROADMAP_PATH = ROOT_DIR / "database" / "python_ai_roadmap_curriculum.json"


def _make_memory_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    MemSession = sessionmaker(bind=engine)
    db = MemSession()
    instructor = User(
        username="roadmap_test_inst",
        email="roadmap_test_inst@smartlearn.edu.vn",
        password_hash="hash",
        full_name="Roadmap Instructor",
        role="instructor",
    )
    student = User(
        username="roadmap_test_stu",
        email="roadmap_test_stu@smartlearn.edu.vn",
        password_hash="hash",
        full_name="Roadmap Student",
        role="student",
    )
    db.add_all([instructor, student])
    db.commit()
    return engine, db, instructor, student


def test_python_ai_roadmap_6_classes_structure_and_dag():
    assert ROADMAP_PATH.exists(), "Thiếu file database/python_ai_roadmap_curriculum.json"
    engine, db, instructor, _ = _make_memory_session()
    try:
        load_curriculum_file(db, ROADMAP_PATH, instructor_id=instructor.id)

        courses = {c.code: c for c in db.query(Course).all()}
        assert set(courses.keys()) == {"PY-G1", "PY-G2", "PY-G3", "PY-G4", "PY-G5", "PY-G6"}
        assert all(c.is_published for c in courses.values())

        topics = db.query(Topic).all()
        assert len(topics) == 28
        topic_by_code = {t.code: t for t in topics}

        # Các chương mới trọng yếu phải hiện diện đầy đủ
        for required_code in ("G1-T5", "G2-T5", "G3-T5", "G4-T5", "G6-T1", "G6-T2", "G6-T3", "G6-T4"):
            assert required_code in topic_by_code, f"Thiếu chương mới {required_code}"

        # Đủ 57 bài giảng chuyên sâu (G1-T1 có thêm bài làm quen hàm def/return/type hint) có khối mã Python
        lessons = db.query(Lesson).all()
        assert len(lessons) == 57
        for t in topics:
            t_lessons = [l for l in lessons if l.topic_id == t.id]
            expected_lessons = 3 if t.code == "G1-T1" else 2
            assert len(t_lessons) == expected_lessons, f"Topic {t.code} phải có {expected_lessons} bài giảng"
            for l in t_lessons:
                assert "```python" in (l.content_md or ""), f"Bài '{l.title}' thiếu code mẫu Python"
                assert len(l.content_md or "") >= 800, f"Bài '{l.title}' quá ngắn, chưa đủ độ sâu"

        # Đủ 336 câu hỏi (12 câu/chủ đề), cân bằng 6 theory + 6 code và đủ 3 mức độ khó (1, 2, 3)
        questions = db.query(Question).all()
        assert len(questions) == 336
        for t in topics:
            t_qs = [q for q in questions if q.topic_id == t.id]
            assert len(t_qs) == 12, f"Topic {t.code} phải có 12 câu hỏi"
            theory_cnt = sum(1 for q in t_qs if q.skill_dimension == "theory")
            code_cnt = sum(1 for q in t_qs if q.skill_dimension == "code")
            assert theory_cnt == 6 and code_cnt == 6, f"Topic {t.code} cần cân bằng 6 theory + 6 code"
            weights = {q.difficulty_weight for q in t_qs}
            assert weights == {1, 2, 3}, f"Topic {t.code} cần đủ 3 mức khó 1, 2, 3"
            for q in t_qs:
                assert q.question_type in QUESTION_TYPES
                assert q.primary_error_type in ERROR_TYPES
                if q.question_type != "fill_in_code":
                    assert isinstance(q.options_json, list) and len(q.options_json) >= 4

        # Đủ 116 bài tập code (các chủ đề đã tách bài ghép nhầm G1-T2, G1-T4, G4-T1 và chuyển bài Test Runner sang G4-T3 có 5 bài; còn lại 4 bài), đủ 3 mức khó (1, 2, 3) và test cases mẫu + ẩn
        exercises = db.query(CodingExercise).all()
        assert len(exercises) == 116
        five_ex_topics = {"G1-T2", "G1-T4", "G4-T1", "G4-T3"}
        for t in topics:
            t_exs = [e for e in exercises if e.topic_id == t.id]
            expected_exs = 5 if t.code in five_ex_topics else 4
            assert len(t_exs) == expected_exs, f"Topic {t.code} phải có {expected_exs} bài tập code"
            ex_weights = {e.difficulty_weight for e in t_exs}
            assert ex_weights == {1, 2, 3}, f"Topic {t.code} cần bài code đủ mức dễ/vừa/khó"
            for ex in t_exs:
                assert ex.starter_code and ex.solution_code
                assert ex.hint_level_1 and ex.hint_level_2
                assert len(ex.test_cases) >= 4
                assert any(not tc.is_hidden for tc in ex.test_cases)
                assert any(tc.is_hidden for tc in ex.test_cases)

        # Kiểm chứng Lớp 5 dùng thật NumPy/Pandas và Lớp 6 dùng thật scikit-learn
        g5_course_id = courses["PY-G5"].id
        g6_course_id = courses["PY-G6"].id
        for ex in exercises:
            topic = db.get(Topic, ex.topic_id)
            mods = detect_imported_modules(ex.solution_code)
            if topic.course_id == g5_course_id:
                assert mods & {"numpy", "pandas"}, f"Bài Lớp 5 '{ex.title}' phải dùng NumPy hoặc Pandas thật"
            if topic.course_id == g6_course_id:
                assert "sklearn" in mods, f"Bài Lớp 6 '{ex.title}' phải dùng scikit-learn thật"

        # Kiểm tra phân tầng Bắt buộc (Core) vs Mở rộng (Optional) ở Lớp 3–4
        optional_codes = {t.code for t in topics if t.is_optional}
        assert optional_codes == {"G3-T4", "G4-T1", "G4-T2", "G4-T4"}

        # Kiểm tra DAG liên thông 6 lớp không chu trình + tách nhánh mở rộng không chặn đường sang G5/G6
        edges = [(r.prerequisite_topic_id, r.topic_id) for r in db.query(TopicPrerequisite).all()]
        assert len(edges) == 27
        is_valid, cycle_path, err = validate_dag(nodes=[t.id for t in topics], edges=edges)
        assert is_valid is True, f"DAG không hợp lệ: {err}"
        assert cycle_path is None
        topo = topological_sort(nodes=[t.id for t in topics], edges=edges)
        assert len(topo) == 28
        assert (topic_by_code["G1-T5"].id, topic_by_code["G2-T1"].id) in edges
        assert (topic_by_code["G2-T5"].id, topic_by_code["G3-T1"].id) in edges
        # Tách nhánh G3: G3-T3 -> G3-T5 (Bắt buộc) và G3-T3 -> G3-T4 (Mở rộng, không chặn G3-T5)
        assert (topic_by_code["G3-T3"].id, topic_by_code["G3-T5"].id) in edges
        assert (topic_by_code["G3-T3"].id, topic_by_code["G3-T4"].id) in edges
        assert (topic_by_code["G3-T4"].id, topic_by_code["G3-T5"].id) not in edges
        # Tách nhánh G4: G3-T5 -> G4-T3 -> G4-T5 (Bắt buộc) đi thẳng lên G5-T1, không bị G4-T1/G4-T2/G4-T4 chặn
        assert (topic_by_code["G3-T5"].id, topic_by_code["G4-T3"].id) in edges
        assert (topic_by_code["G4-T3"].id, topic_by_code["G4-T5"].id) in edges
        assert (topic_by_code["G3-T5"].id, topic_by_code["G4-T1"].id) in edges
        assert (topic_by_code["G4-T3"].id, topic_by_code["G4-T4"].id) in edges
        assert (topic_by_code["G4-T4"].id, topic_by_code["G4-T5"].id) not in edges
        assert (topic_by_code["G4-T5"].id, topic_by_code["G5-T1"].id) in edges
        assert (topic_by_code["G5-T4"].id, topic_by_code["G6-T1"].id) in edges
    finally:
        db.close()
        engine.dispose()


def test_python_ai_roadmap_all_coding_solutions_pass():
    engine, db, instructor, student = _make_memory_session()
    try:
        load_curriculum_file(db, ROADMAP_PATH, instructor_id=instructor.id)
        exercises = db.query(CodingExercise).order_by(CodingExercise.id.asc()).all()
        assert len(exercises) == 116

        for ex in exercises:
            topic = db.get(Topic, ex.topic_id)
            exec_res = simulate_worker_execution(
                code=ex.solution_code or "",
                test_cases=ex.test_cases,
                time_limit_sec=float(ex.time_limit_sec or 3),
            )
            graded = grade_coding_submission(
                db=db,
                student_id=student.id,
                course_id=topic.course_id,
                exercise=ex,
                submitted_code=ex.solution_code or "",
                execution_results=exec_res,
                record_attempt=False,
            )
            assert graded["all_passed"] is True, (
                f"Bài '{ex.title}' ({topic.code}) thất bại: {graded['diagnostic_message']}"
            )
    finally:
        db.close()
        engine.dispose()
