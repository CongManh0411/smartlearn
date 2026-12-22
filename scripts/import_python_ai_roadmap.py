"""
Công cụ tổng hợp, kiểm chứng và nạp Lộ trình 6 Lớp Python -> Data Science & Machine Learning (PY-G1 .. PY-G6)
chuẩn Phương án B vào SmartLearn.

Cách dùng:
1. Sinh file `database/python_ai_roadmap_curriculum.json` và tự kiểm chứng 100% trong SQLite bộ nhớ:
       .venv\\Scripts\\python.exe scripts/import_python_ai_roadmap.py
2. Sinh JSON, kiểm chứng 100% và nạp trực tiếp vào CSDL MySQL đang chạy của SmartLearn:
       .venv\\Scripts\\python.exe scripts/import_python_ai_roadmap.py --apply-db
"""

from __future__ import annotations

import argparse
import copy
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, SessionLocal, ensure_mysql_database_exists, ensure_schema_columns
from app.models import CodingExercise, Course, Lesson, Question, Topic, TopicPrerequisite, User
from app.seed import seed_initial_data
from app.services.coding_grader import grade_coding_submission, simulate_worker_execution
from app.services.dag_validator import topological_sort, validate_dag
from app.services.json_importer import load_curriculum_file

from scripts.curriculum_roadmap.stage1_basics import STAGE1_COURSE
from scripts.curriculum_roadmap.stage2_data_structures import STAGE2_COURSE
from scripts.curriculum_roadmap.stage3_intermediate_oop import STAGE3_COURSE
from scripts.curriculum_roadmap.stage4_advanced import STAGE4_COURSE
from scripts.curriculum_roadmap.stage5_data_science_ai import STAGE5_COURSE
from scripts.curriculum_roadmap.stage6_machine_learning import STAGE6_COURSE

ROADMAP_JSON_PATH = ROOT_DIR / "database" / "python_ai_roadmap_curriculum.json"


def balance_quiz_options(payload: dict, seed: int = 20261223) -> dict:
    """
    Xáo trộn thứ tự phương án A/B/C/D một cách tất định (deterministic) và cân bằng
    tỷ lệ đáp án đúng theo từng question_type (tránh học viên đoán mò theo chữ A).
    Đảm bảo đồng bộ chính xác `opt["key"]` và `q["correct_answer"]`.
    """
    result = copy.deepcopy(payload)
    rng = random.Random(seed)
    keys = ["A", "B", "C", "D"]
    slot_pool_by_type: dict[str, list[str]] = defaultdict(list)

    for course in result.get("courses", []):
        for topic in course.get("topics", []):
            for q in topic.get("questions", []):
                opts = q.get("options_json")
                if not isinstance(opts, list) or len(opts) != 4:
                    continue
                old_correct = q.get("correct_answer")
                correct_opt = None
                distractors = []
                for opt in opts:
                    if opt.get("key") == old_correct:
                        correct_opt = opt
                    else:
                        distractors.append(opt)
                if correct_opt is None or len(distractors) != 3:
                    continue

                qtype = q.get("question_type", "unknown")
                if not slot_pool_by_type[qtype]:
                    batch = keys.copy()
                    rng.shuffle(batch)
                    slot_pool_by_type[qtype].extend(batch)
                target_key = slot_pool_by_type[qtype].pop()

                rng.shuffle(distractors)
                new_opts = []
                d_iter = iter(distractors)
                for k in keys:
                    chosen = correct_opt if k == target_key else next(d_iter)
                    new_opt = dict(chosen)
                    new_opt["key"] = k
                    new_opts.append(new_opt)

                q["options_json"] = new_opts
                q["correct_answer"] = target_key
    return result


def build_roadmap_payload() -> dict:
    payload = {
        "schema_version": "smartlearn.curriculum.v1",
        "track": "Python cho Data Science & Nhập môn Machine Learning (6 lớp)",
        "courses": [
            STAGE1_COURSE,
            STAGE2_COURSE,
            STAGE3_COURSE,
            STAGE4_COURSE,
            STAGE5_COURSE,
            STAGE6_COURSE,
        ],
    }
    return balance_quiz_options(payload)


def write_roadmap_json(output_path: Path = ROADMAP_JSON_PATH) -> dict:
    payload = build_roadmap_payload()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return payload


def verify_roadmap_in_memory(json_path: Path = ROADMAP_JSON_PATH) -> dict:
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    MemSession = sessionmaker(bind=engine)
    db = MemSession()
    try:
        instructor = User(
            username="roadmap_inst",
            email="roadmap_inst@smartlearn.edu.vn",
            password_hash="hash",
            full_name="Giảng viên Python & AI",
            role="instructor",
        )
        student = User(
            username="roadmap_stu",
            email="roadmap_stu@smartlearn.edu.vn",
            password_hash="hash",
            full_name="Học viên Kiểm thử",
            role="student",
        )
        db.add_all([instructor, student])
        db.commit()

        stats = load_curriculum_file(db, json_path, instructor_id=instructor.id)

        courses = db.query(Course).order_by(Course.code.asc()).all()
        topics = db.query(Topic).all()
        lessons = db.query(Lesson).all()
        questions = db.query(Question).all()
        exercises = db.query(CodingExercise).order_by(CodingExercise.id.asc()).all()
        edges = [(r.prerequisite_topic_id, r.topic_id) for r in db.query(TopicPrerequisite).all()]

        is_valid, cycle_path, err = validate_dag(nodes=[t.id for t in topics], edges=edges)
        if not is_valid:
            raise RuntimeError(f"DAG không hợp lệ: {err} ({cycle_path})")
        topo = topological_sort(nodes=[t.id for t in topics], edges=edges)
        if len(topo) != len(topics):
            raise RuntimeError("Topological sort không phủ hết các chủ đề.")

        # Kiểm chứng 100% solution_code của toàn bộ bài tập gõ code qua coding_grader
        failed_exercises: list[str] = []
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
            if not graded["all_passed"]:
                failed_exercises.append(
                    f"{topic.code} | {ex.title} ({graded['passed_count']}/{graded['total_count']}): {graded['diagnostic_message']}"
                )

        if failed_exercises:
            details = "\n - ".join(failed_exercises)
            raise RuntimeError(f"Phát hiện bài tập gõ code chưa pass 100% Test Cases:\n - {details}")

        return {
            "stats": stats,
            "courses": len(courses),
            "topics": len(topics),
            "edges": len(edges),
            "lessons": len(lessons),
            "questions": len(questions),
            "exercises": len(exercises),
            "passed_exercises": len(exercises),
        }
    finally:
        db.close()
        engine.dispose()


def apply_to_live_db(json_path: Path = ROADMAP_JSON_PATH) -> dict[str, int]:
    ensure_mysql_database_exists()
    Base.metadata.create_all(bind=SessionLocal.kw["bind"])
    ensure_schema_columns(SessionLocal.kw["bind"])
    db = SessionLocal()
    try:
        seed_initial_data(db, seed_curriculum=False)
        instructor = db.query(User).filter(User.role == "instructor").order_by(User.id.asc()).first()
        if instructor is None:
            instructor = db.query(User).order_by(User.id.asc()).first()
        if instructor is None:
            raise RuntimeError("Không tìm thấy tài khoản giảng viên trong CSDL để gán khóa học.")
        return load_curriculum_file(
            db,
            json_path,
            instructor_id=instructor.id,
            sync_prerequisites=True,
        )
    finally:
        db.close()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Xuất, kiểm chứng và nạp lộ trình 6 lớp Python -> Data Science/ML vào SmartLearn."
    )
    parser.add_argument(
        "--apply-db",
        action="store_true",
        help="Nạp trực tiếp 6 lớp học vào CSDL MySQL đang cấu hình trong .env sau khi kiểm chứng thành công.",
    )
    parser.add_argument(
        "--db-only",
        action="store_true",
        help="Chỉ nạp file JSON đã sinh sẵn vào CSDL MySQL (bỏ qua bước kiểm chứng lại in-memory).",
    )
    args = parser.parse_args()

    if args.db_only:
        stats = apply_to_live_db(ROADMAP_JSON_PATH)
        print(f"[DB] Đã nạp thành công 5 lớp vào MySQL SmartLearn: {stats}")
        return 0

    write_roadmap_json(ROADMAP_JSON_PATH)
    print(f"[1/2] Đã xuất bộ học liệu chuẩn Phương án B ra: {ROADMAP_JSON_PATH}")

    report = verify_roadmap_in_memory(ROADMAP_JSON_PATH)
    print(
        f"[2/2] Kiểm chứng in-memory THÀNH CÔNG 100%: "
        f"{report['courses']} lớp học, {report['topics']} chương ({report['edges']} cạnh DAG liên lớp), "
        f"{report['lessons']} bài giảng, {report['questions']} câu trắc nghiệm, "
        f"{report['passed_exercises']}/{report['exercises']} bài tập code PASS 100% Test Cases!"
    )

    if args.apply_db:
        stats = apply_to_live_db(ROADMAP_JSON_PATH)
        print(f"[DB] Đã nạp thành công vào MySQL SmartLearn: {stats}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
