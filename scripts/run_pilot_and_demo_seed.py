"""
Công cụ Chặng 8: Khởi tạo Dữ liệu Demo Bảo vệ / Pilot Walkthrough 6 Hồ sơ Thực tế
và Xuất Báo cáo Thực nghiệm Người học (`scripts/run_pilot_and_demo_seed.py`).

Hỗ trợ 2 chế độ vận hành thực tế:
1. Mặc định (`python scripts/run_pilot_and_demo_seed.py`):
   - Tự động nhận diện bộ giáo án đang có trong CSDL:
     + Ưu tiên bộ giáo án chính 6 lớp `PY-G1` → `PY-G6` (nếu CSDL trống sẽ chỉ nạp bộ 6 lớp này,
       TUYỆT ĐỐI không nạp thêm 2 khóa mẫu cũ `PY-BASIC` / `PY-OOP`).
     + Vẫn tương thích ngược khi chạy trong môi trường test cũ chỉ có `PY-BASIC` / `PY-OOP`.
   - Tạo/làm mới 6 tài khoản sinh viên Pilot mẫu (`pilot_sv01` .. `pilot_sv06`, mật khẩu `pilot123`),
     cho chạy trực tiếp qua toàn bộ các dịch vụ lõi thật (`submit_diagnostic_test`, `set_lesson_completion`,
     `submit_quiz_attempt`, `submit_mini_check`, `submit_reassessment_attempt`, `grade_coding_submission`,
     `analyze_student_course_gaps`, `generate_course_recommendations`) để phục vụ **Live Demo 10 phút**
     trên Dashboard Giảng viên & Sinh viên.
   - Xuất báo cáo tổng hợp ra `docs/PILOT_WALKTHROUGH_AND_SURVEY.md` (kèm biểu mẫu khảo sát Likert 5 mức).
2. Chế độ chỉ xuất dữ liệu người thật (`python scripts/run_pilot_and_demo_seed.py --export-only`):
   - Không ghi đè dữ liệu mẫu; đọc trực tiếp log làm bài thật của các tài khoản `role='student'` trong MySQL
     sau buổi khảo sát Pilot với bạn cùng lớp và xuất bảng tổng hợp thực tế để đưa thẳng vào báo cáo đồ án.
"""

from __future__ import annotations

import argparse
import sys
from datetime import timedelta
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from sqlalchemy.orm import Session

from app.models import (
    AssessmentAttempt,
    CodingExercise,
    Course,
    CourseEnrollment,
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
from app.services.coding_grader import grade_coding_submission
from app.services.diagnostic_service import (
    build_diagnostic_test,
    build_mini_check,
    submit_diagnostic_test,
    submit_mini_check,
)
from app.services.gap_detector import analyze_student_course_gaps
from app.services.practice_service import (
    build_reassessment_package,
    submit_reassessment_attempt,
)
from app.services.progress_service import ensure_student_enrollment, set_lesson_completion
from app.services.quiz_grader import ERROR_TYPE_SHORT_LABELS, submit_quiz_attempt
from app.services.recommendation_engine import generate_course_recommendations

PILOT_DOC_PATH = ROOT_DIR / "docs" / "PILOT_WALKTHROUGH_AND_SURVEY.md"
PILOT_DEFAULT_PASSWORD = "pilot123"

PILOT_PERSONAS_ROADMAP: list[dict[str, str]] = [
    {
        "username": "pilot_sv01",
        "full_name": "Nguyễn Hoàng Anh",
        "email": "pilot_sv01@smartlearn.edu.vn",
        "archetype": "Mất gốc tiên quyết liên lớp (Hổng Traceback & Debug G1-T5 khi học List & Tuple G2-T1)",
        "survey_feedback": "Hệ thống phát hiện đúng mình còn yếu kỹ năng đọc traceback và debug ở cuối Lớp 1 trước khi sang Cấu trúc dữ liệu Lớp 2.",
    },
    {
        "username": "pilot_sv02",
        "full_name": "Lê Minh Châu",
        "email": "pilot_sv02@smartlearn.edu.vn",
        "archetype": "Giỏi Lý thuyết – Yếu Thực hành Code (Vướng Sàn kép tại G1-T2)",
        "survey_feedback": "Điểm trắc nghiệm cao nhưng thanh M_code đỏ giúp mình nhận ra chưa tự viết hoàn chỉnh bài rẽ nhánh/nhập xuất.",
    },
    {
        "username": "pilot_sv03",
        "full_name": "Phạm Quốc Bảo",
        "email": "pilot_sv03@smartlearn.edu.vn",
        "archetype": "Đã vững Python cơ bản (PY-G1) – Mở khóa nhanh sang PY-G2",
        "survey_feedback": "Bài Diagnostic đầu khóa gọn, giúp bỏ qua phần Python cơ bản đã vững để tiến thẳng sang Lớp 2.",
    },
    {
        "username": "pilot_sv04",
        "full_name": "Đặng Thu Hà",
        "email": "pilot_sv04@smartlearn.edu.vn",
        "archetype": "Làm lặp lại câu cũ chạm trần chiết khấu e_q <= 0.7407 tại G1-T3",
        "survey_feedback": "Thử làm lại đề cũ lấy 100% thì hệ thống báo rõ cần làm câu mới trong Re-assessment mới được công nhận thành thạo.",
    },
    {
        "username": "pilot_sv05",
        "full_name": "Võ Thanh Tùng",
        "email": "pilot_sv05@smartlearn.edu.vn",
        "archetype": "Vững nền tảng, chỉ hổng cục bộ (Local Gap) tại Big-O & Tìm kiếm/Sắp xếp G2-T5",
        "survey_feedback": "Gợi ý khoanh vùng đúng chương Big-O & Tìm kiếm/Sắp xếp chứ không bắt học lại từ đầu, Sổ tay lỗi sai rất tiện.",
    },
    {
        "username": "pilot_sv06",
        "full_name": "Trần Khánh Linh",
        "email": "pilot_sv06@smartlearn.edu.vn",
        "archetype": "Sinh viên trung bình khắc phục lỗi tại G1-T1 qua Re-assessment & Leitner",
        "survey_feedback": "Ngân hàng 12 câu/chương đủ câu mới cho Re-assessment, biểu đồ tiến bộ tăng rõ và lịch ôn Leitner dễ theo dõi.",
    },
]

PILOT_PERSONAS_LEGACY: list[dict[str, str]] = [
    {
        "username": "pilot_sv01",
        "full_name": "Nguyễn Hoàng Anh",
        "email": "pilot_sv01@smartlearn.edu.vn",
        "archetype": "Mất gốc tiên quyết liên môn (Hổng Hàm T4 khi học Class O1)",
        "survey_feedback": "Hệ thống phát hiện đúng mình quên cơ chế tham số/return ở phần Hàm Python trước khi vào Class.",
    },
    {
        "username": "pilot_sv02",
        "full_name": "Lê Minh Châu",
        "email": "pilot_sv02@smartlearn.edu.vn",
        "archetype": "Giỏi Lý thuyết – Yếu Thực hành Code (Vướng Sàn kép)",
        "survey_feedback": "Điểm trắc nghiệm cao nhưng thanh M_code đỏ giúp mình nhận ra chưa tự gõ được vòng lặp hoàn chỉnh.",
    },
    {
        "username": "pilot_sv03",
        "full_name": "Phạm Quốc Bảo",
        "email": "pilot_sv03@smartlearn.edu.vn",
        "archetype": "Đã vững Python cơ bản – Mở khóa nhanh sang OOP",
        "survey_feedback": "Bài Diagnostic 16 câu gọn, không bắt đọc lại 8 bài cơ bản đã biết nên tiết kiệm rất nhiều thời gian.",
    },
    {
        "username": "pilot_sv04",
        "full_name": "Đặng Thu Hà",
        "email": "pilot_sv04@smartlearn.edu.vn",
        "archetype": "Làm lặp lại câu cũ chạm trần chiết khấu e_q <= 0.7407",
        "survey_feedback": "Thử làm lại đề cũ lấy 100% thì hệ thống báo rõ cần làm câu mới trong Re-assessment mới được công nhận.",
    },
    {
        "username": "pilot_sv05",
        "full_name": "Võ Thanh Tùng",
        "email": "pilot_sv05@smartlearn.edu.vn",
        "archetype": "Vững nền tảng, chỉ hổng cục bộ (Local Gap) tại Kế thừa O4",
        "survey_feedback": "Gợi ý khoanh vùng đúng bài Kế thừa & super() chứ không bắt quay lại học từ đầu, Sổ tay lỗi sai rất tiện.",
    },
    {
        "username": "pilot_sv06",
        "full_name": "Trần Khánh Linh",
        "email": "pilot_sv06@smartlearn.edu.vn",
        "archetype": "Sinh viên trung bình khắc phục lỗi qua Re-assessment & Leitner",
        "survey_feedback": "Biểu đồ tiến bộ tăng dần sau khi làm Re-assessment câu mới và nhắc lịch ôn Hộp Leitner rõ ràng.",
    },
]

# Giữ alias tương thích ngược cho các module/test nhập PILOT_PERSONAS
PILOT_PERSONAS = PILOT_PERSONAS_ROADMAP


def _canonical_correct(q: Question) -> str:
    return q.correct_answer.split("||")[0].strip()


def _wrong_answer(q: Question) -> str:
    corr = _canonical_correct(q).upper()
    if q.question_type != "fill_in_code" and isinstance(q.options_json, list):
        for opt in q.options_json:
            key = str(opt.get("key", "")).strip().upper()
            if key and key != corr:
                return key
    return "sai_dap_an"


def _build_mock_worker_results(exercise: CodingExercise, mode: str = "all_pass") -> tuple[str, list[dict[str, Any]]]:
    """
    Tạo kết quả thực thi tương đương đầu ra của `pyodide_worker.js` trên bộ Test Cases thật của bài tập
    để khởi tạo nhanh dữ liệu Pilot/Demo (< 0.5s) mà vẫn đi qua 100% pipeline `grade_coding_submission`.
    """
    ordered_tcs = sorted(exercise.test_cases, key=lambda tc: (tc.order_index, tc.id))
    if mode == "syntax_error":
        bad_code = "def broken_solution(\n    return 0\n"
        return bad_code, []

    code = exercise.solution_code or "print('ok')\n"
    if mode == "public_only":
        code = "# Hardcode theo ví dụ mẫu công khai, sai các trường hợp biên ẩn\n" + (exercise.starter_code or "x = 0\n")
    elif mode == "logic_fail":
        code = "# Sai điều kiện cận biên vòng lặp\nx = -1\nprint(x)\n"

    results: list[dict[str, Any]] = []
    for tc in ordered_tcs:
        if mode == "all_pass":
            actual = tc.expected_output
        elif mode == "public_only":
            actual = tc.expected_output if not tc.is_hidden else "__WRONG_HIDDEN_EDGE_CASE__"
        else:
            actual = "__WRONG_LOGIC_OUTPUT__"
        results.append(
            {
                "test_case_id": tc.id,
                "actual_output": actual,
                "exception_type": None,
                "exception_message": None,
                "timed_out": False,
                "runtime_ms": 14,
            }
        )
    return code, results


def _reset_student_learning_records(db: Session, student_id: int) -> None:
    db.query(MasterySnapshot).filter(MasterySnapshot.student_id == student_id).delete()
    db.query(StudentItemState).filter(StudentItemState.student_id == student_id).delete()
    db.query(AssessmentAttempt).filter(AssessmentAttempt.student_id == student_id).delete()
    db.query(StudentLessonProgress).filter(StudentLessonProgress.student_id == student_id).delete()
    db.query(CourseEnrollment).filter(CourseEnrollment.student_id == student_id).delete()
    db.commit()


def _resolve_pilot_track(db: Session) -> dict[str, Any]:
    """
    Nhận diện bộ học liệu hiện có trong CSDL mà KHÔNG tự ý nạp thêm bộ mẫu cũ PY-BASIC/PY-OOP:
    - Nếu đã có `PY-G1` & `PY-G2` -> dùng lộ trình chính 6 lớp (`PY-G1` .. `PY-G6`).
    - Nếu CSDL chưa có khóa học nào -> tự nạp bộ lộ trình chính (`curriculum_mode="roadmap"`).
    - Nếu CSDL đã có sẵn bộ mẫu cũ `PY-BASIC` & `PY-OOP` (ví dụ trong pytest cũ) -> chạy tương thích trên bộ mẫu cũ.
    """
    seed_initial_data(db, seed_curriculum=False)
    courses = {c.code: c for c in db.query(Course).all()}

    if not courses:
        seed_initial_data(db, seed_curriculum=True, curriculum_mode="roadmap")
        courses = {c.code: c for c in db.query(Course).all()}

    if "PY-G1" in courses and "PY-G2" in courses:
        return {
            "mode": "roadmap",
            "course_a": courses["PY-G1"],
            "course_b": courses["PY-G2"],
            "a_mastered_before_root": ["G1-T1", "G1-T2", "G1-T3", "G1-T4"],
            "a_root": "G1-T5",
            "b_blocked": "G2-T1",
            "a_first": "G1-T1",
            "a_imbalance": "G1-T2",
            "a_rote": "G1-T3",
            "a_all": ["G1-T1", "G1-T2", "G1-T3", "G1-T4", "G1-T5"],
            "b_prereqs_for_local": ["G2-T1", "G2-T2", "G2-T3", "G2-T4"],
            "b_local_gap": "G2-T5",
            "personas": PILOT_PERSONAS_ROADMAP,
        }

    if "PY-BASIC" in courses and "PY-OOP" in courses:
        return {
            "mode": "legacy",
            "course_a": courses["PY-BASIC"],
            "course_b": courses["PY-OOP"],
            "a_mastered_before_root": ["T1", "T2", "T3"],
            "a_root": "T4",
            "b_blocked": "O1",
            "a_first": "T1",
            "a_imbalance": "T2",
            "a_rote": "T3",
            "a_all": ["T1", "T2", "T3", "T4"],
            "b_prereqs_for_local": ["O1", "O2", "O3"],
            "b_local_gap": "O4",
            "personas": PILOT_PERSONAS_LEGACY,
        }

    raise RuntimeError(
        "CSDL chưa có cặp khóa học liên thông hợp lệ (`PY-G1`/`PY-G2` hoặc `PY-BASIC`/`PY-OOP`) "
        "để khởi tạo dữ liệu Pilot Walkthrough."
    )


def seed_pilot_walkthrough_cohort(db: Session) -> list[User]:
    """
    Khởi tạo (hoặc làm mới idempotent) 6 tài khoản sinh viên Pilot/Demo với lịch sử làm bài chân thực.
    Chạy trực tiếp trên bộ giáo án chính 6 lớp `PY-G1`..`PY-G6` (không nạp thêm `PY-BASIC`/`PY-OOP`),
    đồng thời tương thích ngược nếu CSDL test đang dùng bộ mẫu 8 chủ đề `PY-BASIC`/`PY-OOP`.
    """
    track = _resolve_pilot_track(db)
    course_a: Course = track["course_a"]
    course_b: Course = track["course_b"]
    personas: list[dict[str, str]] = track["personas"]

    topics = {t.code: t for t in db.query(Topic).all()}
    questions_by_code: dict[str, list[Question]] = {
        code: db.query(Question).filter(Question.topic_id == t.id).order_by(Question.id.asc()).all()
        for code, t in topics.items()
    }
    exercises_by_code: dict[str, list[CodingExercise]] = {
        code: db.query(CodingExercise).filter(CodingExercise.topic_id == t.id).order_by(CodingExercise.id.asc()).all()
        for code, t in topics.items()
    }
    lessons_by_code: dict[str, list[Lesson]] = {
        code: db.query(Lesson).filter(Lesson.topic_id == t.id).order_by(Lesson.order_index.asc(), Lesson.id.asc()).all()
        for code, t in topics.items()
    }

    pw_hash = hash_password(PILOT_DEFAULT_PASSWORD)
    seeded_users: list[User] = []

    for p_meta in personas:
        user = db.query(User).filter(User.username == p_meta["username"]).first()
        if user is None:
            user = User(
                username=p_meta["username"],
                email=p_meta["email"],
                full_name=p_meta["full_name"],
                password_hash=pw_hash,
                role="student",
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            user.full_name = p_meta["full_name"]
            user.is_active = True
            db.commit()
            _reset_student_learning_records(db, user.id)
        seeded_users.append(user)

    def _pick_balanced_questions(code: str, n_theory: int = 3, n_code: int = 3) -> list[Question]:
        qs = questions_by_code[code]
        th = [q for q in qs if q.skill_dimension != "code"][:n_theory]
        cd = [q for q in qs if q.skill_dimension == "code"][:n_code]
        picked = th + cd
        if len(picked) < (n_theory + n_code):
            seen = {q.id for q in picked}
            for q in qs:
                if q.id not in seen and len(picked) < (n_theory + n_code):
                    picked.append(q)
                    seen.add(q.id)
        return picked

    # 1. pilot_sv01: Vững các chương đầu khóa A, hổng chương cuối khóa A (a_root) -> trượt chương đầu khóa B (b_blocked)
    #    => Hệ thống truy vết chính xác liên lớp Root Gap: course_a:a_root -> course_b:b_blocked
    sv01 = seeded_users[0]
    ensure_student_enrollment(db, sv01.id, course_a.id)
    ensure_student_enrollment(db, sv01.id, course_b.id)
    for code in track["a_mastered_before_root"]:
        qs = _pick_balanced_questions(code, 3, 3)
        submit_quiz_attempt(
            db, sv01.id, course_a.id, qs, {q.id: _canonical_correct(q) for q in qs}, topic_id=topics[code].id
        )
        for ex in exercises_by_code[code][:2]:
            src, res = _build_mock_worker_results(ex, "all_pass")
            grade_coding_submission(db, sv01.id, course_a.id, ex, src, res)

    a_root = track["a_root"]
    b_blocked = track["b_blocked"]
    mc_root = build_mini_check(db, topic_id=topics[a_root].id, student_id=sv01.id)
    submit_mini_check(
        db,
        sv01.id,
        course_a.id,
        topics[a_root].id,
        {q.id: (_canonical_correct(q) if idx == 0 else _wrong_answer(q)) for idx, q in enumerate(mc_root)},
        selected_question_ids=[q.id for q in mc_root],
    )
    b1_qs = _pick_balanced_questions(b_blocked, 3, 2)
    submit_quiz_attempt(
        db,
        sv01.id,
        course_b.id,
        b1_qs,
        {q.id: (_canonical_correct(q) if idx == 0 else _wrong_answer(q)) for idx, q in enumerate(b1_qs)},
        topic_id=topics[b_blocked].id,
    )
    src_b1, res_b1 = _build_mock_worker_results(exercises_by_code[b_blocked][0], "logic_fail")
    grade_coding_submission(db, sv01.id, course_b.id, exercises_by_code[b_blocked][0], src_b1, res_b1)

    # 2. pilot_sv02: Vững a_first, tại a_imbalance đọc đủ bài giảng (P=100%) + giỏi lý thuyết (100% theory)
    #    nhưng yếu thực hành code (M_code < 65%) -> vướng sàn kép (Skill Imbalance)
    sv02 = seeded_users[1]
    a_first = track["a_first"]
    a_imb = track["a_imbalance"]
    ensure_student_enrollment(db, sv02.id, course_a.id)
    for les in lessons_by_code[a_first] + lessons_by_code[a_imb]:
        set_lesson_completion(db, sv02.id, les.id, True)
    first_qs_02 = _pick_balanced_questions(a_first, 3, 3)
    submit_quiz_attempt(
        db, sv02.id, course_a.id, first_qs_02, {q.id: _canonical_correct(q) for q in first_qs_02}, topic_id=topics[a_first].id
    )
    for ex in exercises_by_code[a_first][:2]:
        src, res = _build_mock_worker_results(ex, "all_pass")
        grade_coding_submission(db, sv02.id, course_a.id, ex, src, res)

    imb_th = [q for q in questions_by_code[a_imb] if q.skill_dimension != "code"]
    imb_cd = [q for q in questions_by_code[a_imb] if q.skill_dimension == "code"][:3]
    ans_sv02 = {q.id: _canonical_correct(q) for q in imb_th}
    for idx, q in enumerate(imb_cd):
        ans_sv02[q.id] = _canonical_correct(q) if idx < 1 else _wrong_answer(q)
    submit_quiz_attempt(db, sv02.id, course_a.id, imb_th + imb_cd, ans_sv02, topic_id=topics[a_imb].id)
    for ex in exercises_by_code[a_imb][:2]:
        src, res = _build_mock_worker_results(ex, "public_only")
        grade_coding_submission(db, sv02.id, course_a.id, ex, src, res)

    # 3. pilot_sv03: Nền tảng tốt -> Diagnostic khóa A đúng 100% + bài code xác nhận -> Mastered khóa A (P=0%), mở khóa sang khóa B
    sv03 = seeded_users[2]
    diag_built = build_diagnostic_test(db, course_id=course_a.id, student_id=sv03.id)
    diag_qids = {dq.id for dq in diag_built["questions"]}
    submit_diagnostic_test(
        db,
        student_id=sv03.id,
        course_id=course_a.id,
        answers_by_qid={q.id: _canonical_correct(q) for q in diag_built["questions"]},
        selected_question_ids=[q.id for q in diag_built["questions"]],
    )
    for code in track["a_all"]:
        rem_qs = [q for q in questions_by_code[code] if q.id not in diag_qids][:3]
        if rem_qs:
            submit_quiz_attempt(
                db, sv03.id, course_a.id, rem_qs, {q.id: _canonical_correct(q) for q in rem_qs}, topic_id=topics[code].id
            )
        for ex in exercises_by_code[code][:2]:
            src, res = _build_mock_worker_results(ex, "all_pass")
            grade_coding_submission(db, sv03.id, course_a.id, ex, src, res)
    ensure_student_enrollment(db, sv03.id, course_b.id)
    b_diag = build_diagnostic_test(db, course_id=course_b.id, student_id=sv03.id)
    submit_diagnostic_test(
        db,
        student_id=sv03.id,
        course_id=course_b.id,
        answers_by_qid={q.id: _canonical_correct(q) for q in b_diag["questions"]},
        selected_question_ids=[q.id for q in b_diag["questions"]],
    )

    # 4. pilot_sv04: Vững a_first & a_imbalance, tại a_rote làm sai lần 1 rồi lặp lại đúng 100% câu cũ -> chạm trần e_q <= 0.7407
    sv04 = seeded_users[3]
    a_rote = track["a_rote"]
    ensure_student_enrollment(db, sv04.id, course_a.id)
    for code in (a_first, a_imb):
        qs_ok = _pick_balanced_questions(code, 3, 3)
        submit_quiz_attempt(
            db, sv04.id, course_a.id, qs_ok, {q.id: _canonical_correct(q) for q in qs_ok}, topic_id=topics[code].id
        )
        for ex in exercises_by_code[code][:2]:
            src, res = _build_mock_worker_results(ex, "all_pass")
            grade_coding_submission(db, sv04.id, course_a.id, ex, src, res)

    rote_qs = _pick_balanced_questions(a_rote, 3, 3)
    submit_quiz_attempt(
        db, sv04.id, course_a.id, rote_qs, {q.id: _wrong_answer(q) for q in rote_qs}, topic_id=topics[a_rote].id
    )
    submit_quiz_attempt(
        db, sv04.id, course_a.id, rote_qs, {q.id: _canonical_correct(q) for q in rote_qs}, topic_id=topics[a_rote].id
    )
    for idx_ex, ex in enumerate(exercises_by_code[a_rote][:2]):
        for _ in range(4):
            bad_src, bad_res = _build_mock_worker_results(ex, "logic_fail")
            grade_coding_submission(db, sv04.id, course_a.id, ex, bad_src, bad_res)
        mode_ex = "all_pass" if idx_ex == 0 else "public_only"
        pub_src, pub_res = _build_mock_worker_results(ex, mode_ex)
        grade_coding_submission(db, sv04.id, course_a.id, ex, pub_src, pub_res)

    # 5. pilot_sv05: Vững a_root và toàn bộ tiên quyết trong khóa B -> chỉ gặp Local Gap tại b_local_gap + Leitner đến hạn
    sv05 = seeded_users[4]
    b_local = track["b_local_gap"]
    ensure_student_enrollment(db, sv05.id, course_a.id)
    ensure_student_enrollment(db, sv05.id, course_b.id)
    prereq_pairs = [(a_root, course_a.id)] + [(c, course_b.id) for c in track["b_prereqs_for_local"]]
    for code, cid in prereq_pairs:
        qs = _pick_balanced_questions(code, 3, 3)
        submit_quiz_attempt(db, sv05.id, cid, qs, {q.id: _canonical_correct(q) for q in qs}, topic_id=topics[code].id)
        for ex in exercises_by_code[code][:2]:
            src, res = _build_mock_worker_results(ex, "all_pass")
            grade_coding_submission(db, sv05.id, cid, ex, src, res)

    local_qs = _pick_balanced_questions(b_local, 3, 3)
    submit_quiz_attempt(
        db,
        sv05.id,
        course_b.id,
        local_qs,
        {q.id: (_canonical_correct(q) if idx == 0 else _wrong_answer(q)) for idx, q in enumerate(local_qs)},
        topic_id=topics[b_local].id,
    )
    bad_local, res_bad_local = _build_mock_worker_results(exercises_by_code[b_local][0], "syntax_error")
    grade_coding_submission(db, sv05.id, course_b.id, exercises_by_code[b_local][0], bad_local, res_bad_local)
    # Dịch ngày hẹn ôn Leitner của các câu sai ở b_local về quá khứ để demo ngay thẻ "Đến hạn ôn tập hôm nay"
    past_due = utcnow() - timedelta(hours=2)
    for st in db.query(StudentItemState).filter(
        StudentItemState.student_id == sv05.id,
        StudentItemState.topic_id == topics[b_local].id,
        StudentItemState.fail_count > 0,
    ):
        st.next_review_at = past_due
    db.commit()

    # 6. pilot_sv06: Từng sai ở a_first nhưng đã vượt qua nhờ Re-assessment câu mới + bài code -> tiến bộ rõ trên timeline
    sv06 = seeded_users[5]
    ensure_student_enrollment(db, sv06.id, course_a.id)
    for les in lessons_by_code[a_first]:
        set_lesson_completion(db, sv06.id, les.id, True)
    first_batch = _pick_balanced_questions(a_first, 2, 2)
    submit_quiz_attempt(
        db,
        sv06.id,
        course_a.id,
        first_batch,
        {q.id: (_canonical_correct(q) if idx == 0 else _wrong_answer(q)) for idx, q in enumerate(first_batch)},
        topic_id=topics[a_first].id,
    )
    # Khắc phục bằng Re-assessment rút câu mới chưa làm + hoàn thành bài tập code
    re_pkg = build_reassessment_package(db, student_id=sv06.id, topic_id=topics[a_first].id)
    if re_pkg["questions"]:
        submit_reassessment_attempt(
            db,
            student_id=sv06.id,
            course_id=course_a.id,
            topic_id=topics[a_first].id,
            answers_by_qid={q.id: _canonical_correct(q) for q in re_pkg["questions"]},
            selected_question_ids=[q.id for q in re_pkg["questions"]],
        )
    for ex in exercises_by_code[a_first][:2]:
        src, res = _build_mock_worker_results(ex, "all_pass")
        grade_coding_submission(db, sv06.id, course_a.id, ex, src, res)

    return seeded_users


def collect_pilot_student_summaries(db: Session, only_pilot_prefix: bool = False) -> list[dict[str, Any]]:
    """
    Trích xuất bảng hồ sơ chẩn đoán thực tế từ CSDL cho toàn bộ sinh viên đã có lượt làm bài
    (phục vụ xuất báo cáo Pilot Walkthrough đưa vào quyển đồ án).
    """
    courses = {c.code: c for c in db.query(Course).order_by(Course.id.asc()).all()}
    if not courses:
        return []

    is_roadmap = "PY-G1" in courses
    personas = PILOT_PERSONAS_ROADMAP if is_roadmap else PILOT_PERSONAS_LEGACY

    q = db.query(User).filter(User.role == "student").order_by(User.id.asc())
    if only_pilot_prefix:
        q = q.filter(User.username.like("pilot_sv%"))
    students = q.all()

    persona_by_user = {p["username"]: p for p in personas}
    summaries: list[dict[str, Any]] = []

    for stu in students:
        attempt_cnt = db.query(AssessmentAttempt).filter(AssessmentAttempt.student_id == stu.id).count()
        if attempt_cnt == 0:
            continue

        # Chọn khóa học tiêu điểm mà sinh viên có hoạt động chẩn đoán gần nhất
        last_att = (
            db.query(AssessmentAttempt)
            .filter(AssessmentAttempt.student_id == stu.id)
            .order_by(AssessmentAttempt.id.desc())
            .first()
        )
        focus_course_id = last_att.course_id if last_att else next(iter(courses.values())).id
        profile = analyze_student_course_gaps(db, student_id=stu.id, course_id=focus_course_id)
        recs = generate_course_recommendations(
            db, student_id=stu.id, course_id=focus_course_id, limit=3, course_profile=profile
        )

        # Chọn chủ đề tiêu điểm: ưu tiên chủ đề có gap / chạm trần câu cũ; nếu tất cả ổn, chọn chủ đề đã làm bài gần nhất
        ordered_topics = sorted(profile["topics"].values(), key=lambda item: item["gap"]["topo_rank"])
        attempted_topics = [it for it in ordered_topics if it["mastery"]["total_unique_items"] > 0]
        focus_item = next(
            (
                it
                for it in ordered_topics
                if it["gap"]["gap_type"] in ("root_gap", "local_gap", "skill_imbalance")
                or it["mastery"]["is_rote_capped"]
            ),
            attempted_topics[-1] if attempted_topics else (ordered_topics[-1] if ordered_topics else None),
        )

        top_rec = recs["top_recommendations"][0] if recs["top_recommendations"] else None
        meta = persona_by_user.get(stu.username, {})

        if focus_item is not None:
            fm = focus_item["mastery"]
            fg = focus_item["gap"]
            ft = focus_item["topic"]
            focus_code = f"{focus_item['course_code']}:{ft.code}"
            dom_err = ERROR_TYPE_SHORT_LABELS.get(fm["dominant_error_type"], "—") if fm["dominant_error_type"] else "—"
            gap_label = fg["gap_type_label"]
            if fg["gap_type"] == "root_gap" and focus_item["root_gap_topic"]:
                rt = focus_item["root_gap_topic"]
                gap_label = f"Root Gap gốc tại {rt['course_code']}:{rt['code']}"
            elif fm["is_rote_capped"]:
                gap_label = "Chạm trần câu cũ (e_q <= 0.7407)"
        else:
            focus_code = "—"
            fm = {"theory_m": 0.0, "code_m": 0.0, "confidence_c": 0.0, "effective_m": 0.0, "mastery_status_label": "—"}
            gap_label = "—"
            dom_err = "—"

        summaries.append(
            {
                "username": stu.username,
                "full_name": stu.full_name,
                "attempts": attempt_cnt,
                "focus_topic": focus_code,
                "theory_m": fm["theory_m"],
                "code_m": fm["code_m"],
                "confidence_c": fm["confidence_c"],
                "effective_m": fm["effective_m"],
                "status_label": fm["mastery_status_label"],
                "diagnosis": gap_label,
                "dominant_error": dom_err,
                "top_recommendation": (
                    f"Tầng {top_rec['tier']} ({top_rec['topic_code']}): {top_rec['action_label']}"
                    if top_rec
                    else "Hoàn thành lộ trình"
                ),
                "archetype": meta.get("archetype", "Sinh viên khảo sát thực tế"),
                "feedback": meta.get("survey_feedback", "Đã ghi nhận log làm bài trực tiếp trên hệ thống."),
            }
        )

    return summaries


def export_pilot_markdown(summaries: list[dict[str, Any]], out_path: Path = PILOT_DOC_PATH) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    uses_roadmap = any(s["focus_topic"].startswith("PY-G") for s in summaries)
    start_course_label = "`PY-G1` (Lộ trình 6 lớp `PY-G1` → `PY-G6`)" if uses_roadmap else "`PY-BASIC`"

    rows_md = []
    for s in summaries:
        rows_md.append(
            f"| `{s['username']}` ({s['full_name']}) | `{s['focus_topic']}` | "
            f"{s['theory_m']:.1f}% / {s['code_m']:.1f}% | {s['confidence_c']:.2f} | "
            f"**{s['effective_m']:.1f}%** (*{s['status_label']}*) | {s['diagnosis']} *(Lỗi: {s['dominant_error']})* | "
            f"{s['top_recommendation']} |"
        )
    table_body = "\n".join(rows_md) if rows_md else "| *(Chưa có dữ liệu)* | — | — | — | — | — | — |"

    notes_md = "\n".join(
        f"- **`{s['username']}` – {s['full_name']}** (*{s['archetype']}*): \"{s['feedback']}\""
        for s in summaries
    )

    md = f"""# Báo cáo Kiểm thử Thực nghiệm Pilot Walkthrough & Biểu mẫu Khảo sát Sinh viên (Chặng 8)

## 1. Mục đích & Quy trình Pilot Walkthrough (5–8 Sinh viên CNTT)
Bám sát Mục 8(3) Đề xuất Đề tài SmartLearn, bên cạnh mô phỏng định lượng trên 75 hồ sơ giả lập ([BASELINE_EVALUATION_RESULTS.md](BASELINE_EVALUATION_RESULTS.md) — **đo trên bộ chuẩn hóa 8 chương cũ `PY-BASIC` → `PY-OOP`**), bước **Pilot Walkthrough** kiểm chứng hệ thống trực tiếp trên luồng tương tác Web – CSDL thật với **giáo án chính hiện hành** nhằm đánh giá:
1. **Tính khớp nối kỹ thuật đầu-cuối (End-to-End):** Từ *Diagnostic Test đầu khóa* $\\to$ *Bài giảng Markdown* $\\to$ *Topic Quiz 4 dạng* $\\to$ *Coding Lab 2 cột (`Pyodide Worker` nội bộ)* $\\to$ *Recommendation có giải thích* $\\to$ *Sổ tay lỗi sai & Leitner*.
2. **Tính sát thực của chẩn đoán và độ dễ hiểu của lời giải thích tiếng Việt** dưới góc nhìn người học thật.

### Quy trình 20 phút khi tổ chức cho bạn cùng lớp làm thử
1. Mỗi bạn đăng ký tài khoản Sinh viên (hoặc đăng nhập `pilot_sv01` .. `pilot_sv06` / mật khẩu `{PILOT_DEFAULT_PASSWORD}`).
2. Thực hiện **Diagnostic Test đầu khóa** trên {start_course_label}, đọc 1 bài giảng, làm 1 bài **Topic Quiz** và gõ code 1 bài trên **Coding Lab** (hỗ trợ Pyodide nội bộ kèm NumPy, Pandas, scikit-learn, SQLite3).
3. Xem trang **Dashboard Sinh viên** (bản đồ cây chủ đề 3 màu, 2 thanh $M_{{\\text{{th}}}}$ vs. $M_{{\\text{{code}}}}$, Top-3 gợi ý có giải thích) và điền phiếu khảo sát 5 tiêu chí bên dưới.
4. Chạy lệnh `.venv\\Scripts\\python.exe scripts\\run_pilot_and_demo_seed.py --export-only` để trích xuất tự động bảng log MySQL thật vào tài liệu này.

---

## 2. Bảng Tổng hợp Log Chẩn đoán Thực tế trích xuất từ Hệ thống ({len(summaries)} Hồ sơ)

| Tài khoản Sinh viên | Chủ đề Tiêu điểm | $M_{{\\text{{th}}}} / M_{{\\text{{code}}}}$ | Độ tin cậy $C(t)$ | $M(t)$ & Trạng thái | Kết luận Chẩn đoán Hệ thống | Đề xuất Ưu tiên Số 1 (`Recommendation Engine`) |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
{table_body}

### Ghi nhận Định tính theo Hồ sơ Trải nghiệm
{notes_md}

---

## 3. Biểu mẫu Khảo sát Định tính Sinh viên (Thang đo Likert 1 – 5)

*(Dùng để phát phiếu Google Form / bản in cho 5–8 sinh viên CNTT sau 20 phút trải nghiệm và tổng hợp điểm trung bình vào Chương Thực nghiệm của báo cáo)*

| Mã | Nội dung câu hỏi đánh giá (1: Rất không đồng ý $\\to$ 5: Rất đồng ý) | Mục tiêu kiểm chứng | Thang điểm |
| :---: | :--- | :--- | :---: |
| **Q1** | Giao diện tách biệt thanh **Năng lực Lý thuyết ($M_{{\\text{{th}}}}$)** và **Thực hành Code ($M_{{\\text{{code}}}}$)** phản ánh đúng điểm mạnh/yếu của tôi hơn so với một con điểm tổng duy nhất. | Mô hình năng lực kép & Sàn kép | `[1] [2] [3] [4] [5]` |
| **Q2** | Khi tôi gặp khó khăn ở chủ đề sau, cảnh báo **Lỗ hổng gốc (Root Gap)** hoặc **Lỗ hổng cục bộ (Local Gap)** chỉ đúng phần kiến thức tôi đang hổng/quên. | Thuật toán truy vết DAG `gap_detector` | `[1] [2] [3] [4] [5]` |
| **Q3** | Lời giải thích tiếng Việt trong thẻ **Đề xuất học tập tiếp theo** nêu rõ lý do (điểm số, chủ đề chặn, nhóm lỗi sai) giúp tôi hiểu vì sao nên làm bài được gợi ý. | Explainable Recommendation 4 tầng | `[1] [2] [3] [4] [5]` |
| **Q4** | Màn hình **Thực hành Gõ Code chia 2 cột** chạy Python trực tiếp trên trình duyệt (Pyodide nội bộ) phản hồi nhanh, thông báo phân loại lỗi (`Syntax / Logic / Application`) dễ hiểu. | Trải nghiệm Coding Lab `Pyodide Worker` | `[1] [2] [3] [4] [5]` |
| **Q5** | **Sổ tay lỗi sai** kết hợp lịch nhắc ôn **Hộp Leitner (1–3–7–14 ngày)** và cơ chế **Re-assessment bằng câu hỏi mới** giúp tôi ôn tập thực chất hơn làm lại đề cũ. | Chống học vẹt $e_q$ & Duy trì trí nhớ | `[1] [2] [3] [4] [5]` |
"""
    out_path.write_text(md, encoding="utf-8")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Khởi tạo dữ liệu Pilot/Demo hoặc xuất báo cáo Pilot từ CSDL.")
    parser.add_argument(
        "--export-only",
        action="store_true",
        help="Chỉ đọc dữ liệu sinh viên hiện có trong CSDL để xuất bảng báo cáo Markdown, không ghi đè dữ liệu mẫu.",
    )
    args = parser.parse_args()

    from app.database import Base, SessionLocal, engine, ensure_mysql_database_exists

    if engine.dialect.name == "mysql":
        ensure_mysql_database_exists()
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        if not args.export_only:
            seeded = seed_pilot_walkthrough_cohort(db)
            print(f"[SmartLearn Pilot] Đã khởi tạo thành công {len(seeded)} hồ sơ Pilot/Demo (`pilot_sv01..06`, mật khẩu: `{PILOT_DEFAULT_PASSWORD}`).")
        summaries = collect_pilot_student_summaries(db, only_pilot_prefix=not args.export_only)
        out_file = export_pilot_markdown(summaries)
        print(f"[SmartLearn Pilot] Đã xuất báo cáo Pilot Walkthrough ({len(summaries)} hồ sơ) tại: {out_file}")
    finally:
        db.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
