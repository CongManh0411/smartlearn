"""
Dịch vụ Đánh giá Chẩn đoán Đầu khóa (Diagnostic Test 12–16 câu theo thứ tự Topo)
và Kiểm tra Nhanh Tiên quyết (Mini-Check 4 câu khi C(u) < 0.50) – Chặng 4.

Bám sát Mục 5.3 & Mục 7.2 Đề xuất Đề tài SmartLearn:
1. Diagnostic Test:
   - Rút 12–16 câu hỏi phân tầng đầu khóa theo đúng thứ tự Topo của cây chủ đề DAG.
   - Cân đối hai trục kỹ năng (`theory` và `code`) và phủ đều các bậc trọng số độ khó `w in {1, 2, 3}`
     để lập hồ sơ năng lực kép ban đầu (M_th, M_code, C, M) và phát hiện ngay Root Gap / Local Gap.
   - Đánh dấu `CourseEnrollment.diagnostic_completed = True` sau khi hoàn thành.
2. Mini-Check (4 câu):
   - Phục vụ Bước 2 của thuật toán Knowledge Gap Detection: khi chủ đề v có kết quả thấp mà cha trực tiếp
     `u in Pred(v)` chưa đủ độ tin cậy (`C(u) < 0.50`), rút 4 câu cân đối (2 Lý thuyết + 2 Code, ưu tiên câu chưa làm)
     tại `u` để nâng `C(u) >= 0.5333 >= 0.50` và kết luận chính xác `u` có phải là Root Gap hay không.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable, Optional

from sqlalchemy.orm import Session

from app.models import (
    CourseEnrollment,
    Question,
    StudentItemState,
    Topic,
    TopicPrerequisite,
)
from app.services.dag_validator import topological_sort
from app.services.gap_detector import analyze_student_course_gaps
from app.services.progress_service import ensure_student_enrollment
from app.services.quiz_grader import submit_quiz_attempt

DIAGNOSTIC_MIN_QUESTIONS = 12
DIAGNOSTIC_DEFAULT_TARGET = 16
MINI_CHECK_DEFAULT_COUNT = 4


def _stratify_by_difficulty(
    pool: list[Question],
    quota: int,
    seen_ids: set[int],
) -> list[Question]:
    """
    Chọn `quota` câu hỏi từ `pool` theo nguyên tắc:
    - Ưu tiên câu hỏi chưa từng làm (`q.id not in seen_ids`) trước.
    - Rải đều theo bậc độ khó `difficulty_weight` (1 -> 2 -> 3) theo vòng tròn (round-robin)
      và đa dạng hóa dạng câu hỏi (`question_type`).
    """
    if quota <= 0 or not pool:
        return []

    buckets: dict[int, list[Question]] = defaultdict(list)
    for q in sorted(
        pool,
        key=lambda item: (
            0 if item.id not in seen_ids else 1,
            int(item.difficulty_weight or 1),
            item.question_type,
            item.id,
        ),
    ):
        w = max(1, min(3, int(q.difficulty_weight or 1)))
        buckets[w].append(q)

    selected: list[Question] = []
    used_types: set[str] = set()
    ordered_weights = sorted(buckets.keys())

    while len(selected) < quota:
        progressed = False
        for w in ordered_weights:
            bucket = buckets[w]
            if not bucket:
                continue
            # Ưu tiên dạng câu hỏi chưa xuất hiện trong cùng nhóm nếu cùng trạng thái unseen
            first_is_unseen = bucket[0].id not in seen_ids
            pick_idx = 0
            for idx, cand in enumerate(bucket):
                if (cand.id not in seen_ids) != first_is_unseen:
                    break
                if cand.question_type not in used_types:
                    pick_idx = idx
                    break
            chosen = bucket.pop(pick_idx)
            selected.append(chosen)
            used_types.add(chosen.question_type)
            progressed = True
            if len(selected) >= quota:
                break
        if not progressed:
            break

    return selected


def select_stratified_questions_for_topic(
    questions: list[Question],
    quota: int,
    seen_question_ids: Optional[set[int]] = None,
) -> list[Question]:
    """
    Chọn `quota` câu hỏi cân đối Lý thuyết (`theory`) và Đọc/Điền Code (`code`) cho một chủ đề.
    Nếu một trục không đủ câu hỏi, tự động bù phần thiếu từ trục còn lại.
    """
    if quota <= 0 or not questions:
        return []
    seen = seen_question_ids or set()
    if len(questions) <= quota:
        return sorted(questions, key=lambda q: (int(q.difficulty_weight or 1), q.id))

    theory_pool = [q for q in questions if q.skill_dimension != "code"]
    code_pool = [q for q in questions if q.skill_dimension == "code"]

    th_quota = quota // 2
    cd_quota = quota - th_quota
    # Nếu quota lẻ (VD: 3 câu), ưu tiên chia 1 Lý thuyết + 2 Code (theo tỷ trọng 40/60) nếu đủ câu
    if quota % 2 == 1 and len(code_pool) < cd_quota and len(theory_pool) > th_quota:
        th_quota, cd_quota = cd_quota, th_quota

    picked_th = _stratify_by_difficulty(theory_pool, th_quota, seen)
    picked_cd = _stratify_by_difficulty(code_pool, cd_quota, seen)

    picked_ids = {q.id for q in picked_th} | {q.id for q in picked_cd}
    deficit = quota - len(picked_ids)
    if deficit > 0:
        remaining_pool = [q for q in questions if q.id not in picked_ids]
        picked_extra = _stratify_by_difficulty(remaining_pool, deficit, seen)
        picked_th.extend(picked_extra)

    combined = picked_th + picked_cd
    combined.sort(key=lambda q: (0 if q.skill_dimension != "code" else 1, int(q.difficulty_weight or 1), q.id))
    return combined[:quota]


def get_ordered_course_topics(db: Session, course_id: int) -> list[Topic]:
    """Trả về danh sách chủ đề của khóa học theo thứ tự Topo tất định."""
    topics = (
        db.query(Topic)
        .filter(Topic.course_id == course_id)
        .order_by(Topic.order_index.asc(), Topic.id.asc())
        .all()
    )
    if not topics:
        return []

    topics_map = {t.id: t for t in topics}
    topic_ids = set(topics_map.keys())
    internal_edges = [
        (r.prerequisite_topic_id, r.topic_id)
        for r in db.query(TopicPrerequisite).all()
        if r.prerequisite_topic_id in topic_ids and r.topic_id in topic_ids
    ]
    ordered_ids = topological_sort(
        nodes=topic_ids,
        edges=internal_edges,
        priority_key=lambda tid: (topics_map[tid].order_index, tid),
    )
    return [topics_map[tid] for tid in ordered_ids]


def build_diagnostic_test(
    db: Session,
    course_id: int,
    student_id: Optional[int] = None,
    target_count: int = DIAGNOSTIC_DEFAULT_TARGET,
) -> dict[str, Any]:
    """
    Xây dựng đề kiểm tra Chẩn đoán Đầu khóa (12–16 câu phân tầng theo thứ tự Topo).
    """
    ordered_topics = get_ordered_course_topics(db, course_id)
    if not ordered_topics:
        return {
            "course_id": course_id,
            "ordered_topics": [],
            "questions": [],
            "topic_breakdown": [],
            "total_questions": 0,
            "theory_count": 0,
            "code_count": 0,
        }

    topic_ids = [t.id for t in ordered_topics]
    all_questions = (
        db.query(Question)
        .filter(Question.topic_id.in_(topic_ids))
        .order_by(Question.difficulty_weight.asc(), Question.id.asc())
        .all()
    )
    questions_by_topic: dict[int, list[Question]] = {t.id: [] for t in ordered_topics}
    for q in all_questions:
        questions_by_topic[q.topic_id].append(q)

    seen_qids: set[int] = set()
    if student_id:
        seen_qids = {
            row[0]
            for row in db.query(StudentItemState.question_id)
            .filter(
                StudentItemState.student_id == student_id,
                StudentItemState.topic_id.in_(topic_ids),
                StudentItemState.question_id.isnot(None),
            )
            .all()
            if row[0] is not None
        }

    non_empty_topics = [t for t in ordered_topics if questions_by_topic[t.id]]
    total_available = len(all_questions)
    desired_total = min(max(1, target_count), total_available)

    quotas: dict[int, int] = {t.id: 0 for t in ordered_topics}
    if non_empty_topics and desired_total > 0:
        k = len(non_empty_topics)
        base_q = desired_total // k
        rem = desired_total % k
        for idx, t in enumerate(non_empty_topics):
            alloc = base_q + (1 if idx < rem else 0)
            quotas[t.id] = min(len(questions_by_topic[t.id]), alloc)

        # Phân bổ phần dư (nếu có chủ đề ít câu hỏi hơn hạn ngạch cơ sở) theo thứ tự Topo từ gốc
        allocated = sum(quotas.values())
        while allocated < desired_total:
            added_in_round = False
            for t in non_empty_topics:
                cap = len(questions_by_topic[t.id])
                if quotas[t.id] < cap:
                    quotas[t.id] += 1
                    allocated += 1
                    added_in_round = True
                    if allocated >= desired_total:
                        break
            if not added_in_round:
                break

    selected_questions: list[Question] = []
    topic_breakdown: list[dict[str, Any]] = []
    for rank, t in enumerate(ordered_topics, start=1):
        picked = select_stratified_questions_for_topic(
            questions=questions_by_topic[t.id],
            quota=quotas[t.id],
            seen_question_ids=seen_qids,
        )
        selected_questions.extend(picked)
        th_cnt = sum(1 for q in picked if q.skill_dimension != "code")
        cd_cnt = sum(1 for q in picked if q.skill_dimension == "code")
        topic_breakdown.append(
            {
                "topo_rank": rank,
                "topic_id": t.id,
                "topic_code": t.code,
                "topic_title": t.title,
                "question_count": len(picked),
                "theory_count": th_cnt,
                "code_count": cd_cnt,
            }
        )

    total_th = sum(1 for q in selected_questions if q.skill_dimension != "code")
    total_cd = sum(1 for q in selected_questions if q.skill_dimension == "code")

    return {
        "course_id": course_id,
        "ordered_topics": ordered_topics,
        "questions": selected_questions,
        "topic_breakdown": topic_breakdown,
        "total_questions": len(selected_questions),
        "theory_count": total_th,
        "code_count": total_cd,
    }


def _select_starting_point_from_profile(course_profile: dict[str, Any]) -> Optional[dict[str, Any]]:
    """
    Xác định điểm xuất phát cá nhân hóa ngay sau bài Diagnostic Test dựa trên thứ tự Topo & Lỗ hổng gốc:
    1. Nếu có đề xuất làm Mini-Check ở chủ đề tiên quyết (kể cả liên môn), ưu tiên xác minh trước.
    2. Nếu phát hiện chủ đề yếu / Root Gap / Local Gap, chọn chủ đề có thứ tự Topo nhỏ nhất (gần gốc nhất)
       để học lại từ gốc thay vì học tuần tự máy móc hoặc nhảy cóc.
    3. Nếu tất cả các chủ đề đã kiểm tra đều tốt, chọn chủ đề đầu tiên chưa đạt `mastered` để làm thêm bài gõ code nâng C(t).
    """
    summary = course_profile.get("summary", {})
    mini_checks = summary.get("mini_check_recommendations", [])
    if mini_checks:
        mc = mini_checks[0]
        return {
            "action_type": "mini_check",
            "course_id": mc["course_id"],
            "topic_id": mc["topic_id"],
            "topic_label": f"{mc['course_code']}:{mc['code']}" if mc["is_external"] else mc["code"],
            "topic_title": mc["title"],
            "reason_vi": (
                f"Chủ đề tiên quyết '{mc['code']} – {mc['title']}' chưa đủ dữ liệu đánh giá (C < 0.50). "
                "Hãy làm Mini-Check 4 câu để xác nhận nền tảng trước khi học tiếp."
            ),
        }

    ordered_profiles = sorted(
        course_profile.get("topics", {}).values(),
        key=lambda item: item["gap"]["topo_rank"],
    )
    if not ordered_profiles:
        return None

    # Ưu tiên chủ đề có lỗ hổng (root_gap source / weak / local_gap) gần gốc nhất trên cây Topo
    for item in ordered_profiles:
        t = item["topic"]
        m = item["mastery"]
        g = item["gap"]
        if g["is_root_gap_source"] or m["mastery_status"] == "weak" or g["gap_type"] in ("root_gap", "local_gap"):
            if g["gap_type"] == "root_gap" and item["root_gap_topic"] is not None:
                rt = item["root_gap_topic"]
                return {
                    "action_type": "remediate_root_gap",
                    "course_id": rt["course_id"],
                    "topic_id": rt["topic_id"],
                    "topic_label": f"{rt['course_code']}:{rt['code']}" if rt["is_external"] else rt["code"],
                    "topic_title": rt["title"],
                    "reason_vi": g["explanation_vi"],
                }
            return {
                "action_type": "study_topic",
                "course_id": t.course_id,
                "topic_id": t.id,
                "topic_label": t.code,
                "topic_title": t.title,
                "reason_vi": g["explanation_vi"] or (
                    f"Cần củng cố chủ đề nền tảng '{t.code} – {t.title}' "
                    f"(M_th = {m['theory_m']}%, M_code = {m['code_m']}%)."
                ),
            }

    # Nếu nền tảng trắc nghiệm đầu khóa đã vững, gợi ý chủ đề đầu tiên chưa Mastered để thực hành Gõ Code nâng C(t) >= 0.75
    for item in ordered_profiles:
        t = item["topic"]
        m = item["mastery"]
        if m["mastery_status"] != "mastered":
            return {
                "action_type": "practice_coding",
                "course_id": t.course_id,
                "topic_id": t.id,
                "topic_label": t.code,
                "topic_title": t.title,
                "reason_vi": (
                    f"Bạn có nền tảng đầu vào tốt tại '{t.code} – {t.title}' "
                    f"(M_th = {m['theory_m']}%, M_code = {m['code_m']}%). "
                    f"Hãy thực hành bài Gõ Code để nâng độ tin cậy C({t.code}) từ {m['confidence_c']} lên >= 0.75 và mở khóa Thành thạo!"
                ),
            }

    first_t = ordered_profiles[0]["topic"]
    return {
        "action_type": "completed",
        "course_id": first_t.course_id,
        "topic_id": first_t.id,
        "topic_label": first_t.code,
        "topic_title": first_t.title,
        "reason_vi": "Chúc mừng! Bạn đã đạt chuẩn Thành thạo trên toàn bộ các chủ đề của khóa học.",
    }


def submit_diagnostic_test(
    db: Session,
    student_id: int,
    course_id: int,
    answers_by_qid: dict[int, Optional[str]],
    selected_question_ids: Optional[Iterable[int]] = None,
    mark_enrollment_completed: bool = True,
) -> dict[str, Any]:
    """
    Chấm điểm bài Diagnostic Test đầu khóa:
    1. Chấm từng câu 4 dạng, phân loại 5 nhóm lỗi sai & cập nhật bằng chứng độc nhất `e_q`.
    2. Ghi nhận `AssessmentAttempt(mode='diagnostic')` và tự động chụp `MasterySnapshot` cho toàn bộ chủ đề.
    3. Đánh dấu `CourseEnrollment.diagnostic_completed = True`.
    4. Trả về hồ sơ năng lực kép toàn khóa kèm chẩn đoán Root Gap / Local Gap và điểm xuất phát gợi ý.
    """
    ordered_topics = get_ordered_course_topics(db, course_id)
    topic_rank = {t.id: idx for idx, t in enumerate(ordered_topics)}
    valid_topic_ids = set(topic_rank.keys())

    questions: list[Question] = []
    if selected_question_ids:
        clean_ids = list(dict.fromkeys(int(qid) for qid in selected_question_ids))
        if clean_ids:
            loaded = (
                db.query(Question)
                .filter(Question.id.in_(clean_ids), Question.topic_id.in_(valid_topic_ids))
                .all()
            )
            loaded_map = {q.id: q for q in loaded}
            questions = [loaded_map[qid] for qid in clean_ids if qid in loaded_map]

    if not questions:
        built = build_diagnostic_test(db, course_id=course_id, student_id=student_id)
        questions = built["questions"]

    if not questions:
        raise ValueError("Khóa học chưa có câu hỏi nào để thực hiện Diagnostic Test.")

    questions.sort(key=lambda q: (topic_rank.get(q.topic_id, 999), int(q.difficulty_weight or 1), q.id))

    if mark_enrollment_completed:
        enrollment = ensure_student_enrollment(db, student_id=student_id, course_id=course_id)
    else:
        enrollment = (
            db.query(CourseEnrollment)
            .filter(
                CourseEnrollment.student_id == student_id,
                CourseEnrollment.course_id == course_id,
            )
            .first()
        )

    quiz_result = submit_quiz_attempt(
        db=db,
        student_id=student_id,
        course_id=course_id,
        questions=questions,
        answers_by_qid=answers_by_qid,
        topic_id=None,
        mode="diagnostic",
    )

    if enrollment is not None and mark_enrollment_completed:
        enrollment.diagnostic_completed = True
        db.commit()

    course_profile = analyze_student_course_gaps(db, student_id=student_id, course_id=course_id)
    starting_point = _select_starting_point_from_profile(course_profile)

    return {
        "quiz_result": quiz_result,
        "course_profile": course_profile,
        "starting_point": starting_point,
    }


def build_mini_check(
    db: Session,
    topic_id: int,
    student_id: Optional[int] = None,
    count: int = MINI_CHECK_DEFAULT_COUNT,
) -> list[Question]:
    """
    Rút đề Mini-Check 4 câu tại chủ đề tiên quyết `topic_id` (Mục 7.2 Bước 2: khi C(u) < 0.50),
    ưu tiên câu chưa từng làm và cân đối 2 Lý thuyết + 2 Code.
    """
    all_questions = (
        db.query(Question)
        .filter(Question.topic_id == topic_id)
        .order_by(Question.difficulty_weight.asc(), Question.id.asc())
        .all()
    )
    if not all_questions:
        return []

    seen_qids: set[int] = set()
    if student_id:
        seen_qids = {
            row[0]
            for row in db.query(StudentItemState.question_id)
            .filter(
                StudentItemState.student_id == student_id,
                StudentItemState.topic_id == topic_id,
                StudentItemState.question_id.isnot(None),
            )
            .all()
            if row[0] is not None
        }

    return select_stratified_questions_for_topic(
        questions=all_questions,
        quota=max(1, count),
        seen_question_ids=seen_qids,
    )


def submit_mini_check(
    db: Session,
    student_id: int,
    course_id: int,
    topic_id: int,
    answers_by_qid: dict[int, Optional[str]],
    selected_question_ids: Optional[Iterable[int]] = None,
) -> dict[str, Any]:
    """
    Chấm điểm bài Mini-Check 4 câu tại `topic_id`, lưu `AssessmentAttempt(mode='mini_check')`
    và tự động đồng bộ lại `MasterySnapshot` + `gap_type` cho cả chủ đề tiên quyết lẫn các chủ đề hậu duệ.
    """
    questions: list[Question] = []
    if selected_question_ids:
        clean_ids = list(dict.fromkeys(int(qid) for qid in selected_question_ids))
        if clean_ids:
            loaded = (
                db.query(Question)
                .filter(Question.id.in_(clean_ids), Question.topic_id == topic_id)
                .all()
            )
            loaded_map = {q.id: q for q in loaded}
            questions = [loaded_map[qid] for qid in clean_ids if qid in loaded_map]

    if not questions:
        questions = build_mini_check(db, topic_id=topic_id, student_id=student_id)

    if not questions:
        raise ValueError("Chủ đề tiên quyết chưa có câu hỏi để thực hiện Mini-Check.")

    quiz_result = submit_quiz_attempt(
        db=db,
        student_id=student_id,
        course_id=course_id,
        questions=questions,
        answers_by_qid=answers_by_qid,
        topic_id=topic_id,
        mode="mini_check",
    )
    course_profile = analyze_student_course_gaps(db, student_id=student_id, course_id=course_id)
    topic_profile = course_profile["topics"].get(topic_id)

    return {
        "quiz_result": quiz_result,
        "topic_profile": topic_profile,
        "course_profile": course_profile,
    }
