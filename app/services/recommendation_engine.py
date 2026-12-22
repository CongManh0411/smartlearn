"""
Mô-đun Recommendation Engine có Giải thích (Explainable Recommendation) – Chặng 5.

Bám sát Mục 7.4 Đề xuất Đề tài SmartLearn:
Công thức điểm ưu tiên chủ đề:
    PS(t) = Base_group + w_gap * (1 - M(t)/100) + w_block * B(t)

Phân tầng 4 mức ưu tiên chặt chẽ không chồng lấn:
- Tầng 1 [70..100]: Khắc phục Root Gap (hoặc đề xuất Mini-Check 4 câu khi cha trực tiếp C(u) < 0.50).
    Base_group = 70.0, w_gap = 20.0, w_block = 10.0  => PS in [70.0, 100.0]
- Tầng 2 [55..69]:  Re-assessment bằng câu hỏi/bài code mới khi chạm trần câu cũ (`is_rote_capped`)
                    hoặc thiếu độ tin cậy đánh giá (`C(t) < 0.75`).
    Base_group = 55.0, w_gap = 9.0,  w_block = 5.0   => PS in [55.0, 69.0]
- Tầng 3 [40..54]:  Củng cố Local Gap / Skill Imbalance (vướng sàn kép M_th < 60 hoặc M_code < 65).
    Base_group = 40.0, w_gap = 9.0,  w_block = 5.0   => PS in [40.0, 54.0]
- Tầng 4 [20..39]:  Mở khóa chủ đề mới hợp lệ trên DAG (các tiên quyết đã ổn) & nhắc ôn tập câu từng sai.
    Base_group = 20.0, w_gap = 12.0, w_block = 7.0   => PS in [20.0, 39.0]

Ánh xạ nhóm lỗi sai chiếm ưu thế `dominant_error_type` sang hành động học tập cụ thể
kèm lời giải thích tiếng Việt chứa đầy đủ tham số thực tế (M_th, M_code, M, C, B(u), tên chủ đề, nhóm lỗi).
"""

from __future__ import annotations

from typing import Any, Optional

from sqlalchemy.orm import Session

from app.models import (
    CodingExercise,
    Course,
    ERROR_TYPES,
    Lesson,
    StudentItemState,
    Topic,
)
from app.services.gap_detector import analyze_student_course_gaps
from app.services.quiz_grader import ERROR_TYPE_LABELS, ERROR_TYPE_SHORT_LABELS

# Bộ tham số công thức PS(t) = Base_group + w_gap * (1 - M(t)/100) + w_block * B(t)
TIER_FORMULA_PARAMS: dict[int, dict[str, float]] = {
    1: {"base_group": 70.0, "w_gap": 20.0, "w_block": 10.0, "min_score": 70.0, "max_score": 100.0},
    2: {"base_group": 55.0, "w_gap": 9.0, "w_block": 5.0, "min_score": 55.0, "max_score": 69.0},
    3: {"base_group": 40.0, "w_gap": 9.0, "w_block": 5.0, "min_score": 40.0, "max_score": 54.0},
    4: {"base_group": 20.0, "w_gap": 12.0, "w_block": 7.0, "min_score": 20.0, "max_score": 39.0},
}

TIER_META: dict[int, dict[str, str]] = {
    1: {
        "label": "Tầng 1 – Khắc phục Lỗ hổng Gốc / Mini-Check",
        "short_label": "Tầng 1 (Ưu tiên cao nhất)",
        "badge_class": "bg-danger text-white",
        "border_class": "border-danger",
    },
    2: {
        "label": "Tầng 2 – Re-assessment bằng Câu hỏi Mới",
        "short_label": "Tầng 2 (Đánh giá lại)",
        "badge_class": "bg-warning text-dark",
        "border_class": "border-warning",
    },
    3: {
        "label": "Tầng 3 – Củng cố Local Gap / Lệch kỹ năng",
        "short_label": "Tầng 3 (Củng cố)",
        "badge_class": "bg-info text-dark",
        "border_class": "border-info",
    },
    4: {
        "label": "Tầng 4 – Mở khóa Chủ đề Mới & Ôn tập Lỗi sai",
        "short_label": "Tầng 4 (Mở khóa / Ôn tập)",
        "badge_class": "bg-success text-white",
        "border_class": "border-success",
    },
}

# Ánh xạ 5 nhóm lỗi sai lập trình sang chiến lược & hành động học tập cụ thể
ERROR_ACTION_STRATEGIES: dict[str, dict[str, str]] = {
    "concept": {
        "action_type": "lesson_and_smart_practice",
        "action_label": "Đọc lại Bài giảng Lý thuyết & làm Smart Practice (Concept)",
        "advice_vi": "ôn kỹ lại bài giảng lý thuyết để nắm chắc bản chất khái niệm rồi luyện gói Smart Practice nhóm Concept Error",
    },
    "syntax": {
        "action_type": "smart_practice",
        "action_label": "Luyện Smart Practice (Syntax) & Thực hành Gõ Code",
        "advice_vi": "làm gói Smart Practice nhóm Syntax Error để rèn quy tắc cú pháp/từ khóa Python rồi kiểm chứng trên Coding Lab",
    },
    "logic": {
        "action_type": "coding_and_smart_practice",
        "action_label": "Luyện Smart Practice (Logic) & Kiểm thử biên Coding Lab",
        "advice_vi": "luyện gói Smart Practice nhóm Logic Error để rà soát điều kiện rẽ nhánh/cận biên vòng lặp và thực hành trên Coding Lab",
    },
    "code_tracing": {
        "action_type": "smart_practice",
        "action_label": "Luyện Smart Practice (Code Tracing – Đọc hiểu luồng chạy)",
        "advice_vi": "làm gói Smart Practice nhóm Code Tracing Error để luyện theo dõi trạng thái biến và luồng thực thi từng dòng",
    },
    "application": {
        "action_type": "coding_lab",
        "action_label": "Thực hành Gõ Code trên Coding Lab & Smart Practice",
        "advice_vi": "trực tiếp gõ code trên Coding Lab (chấm Test Cases tự động) kết hợp Smart Practice nhóm Application Error để tăng kỹ năng lắp ghép bài toán",
    },
}


def compute_priority_score(
    tier: int,
    effective_m: float,
    blocking_factor: float,
) -> float:
    """
    Hàm thuần toán học tính điểm ưu tiên chủ đề PS(t) theo Mục 7.4:
        PS(t) = Base_group + w_gap * (1 - M(t)/100) + w_block * B(t)
    Đảm bảo kết quả nằm gọn trong biên của tầng tương ứng:
        Tầng 1: [70..100], Tầng 2: [55..69], Tầng 3: [40..54], Tầng 4: [20..39].
    """
    if tier not in TIER_FORMULA_PARAMS:
        raise ValueError(f"Tầng ưu tiên không hợp lệ: {tier}. Chỉ nhận 1, 2, 3 hoặc 4.")

    params = TIER_FORMULA_PARAMS[tier]
    m_clamped = max(0.0, min(100.0, float(effective_m or 0.0)))
    b_clamped = max(0.0, min(1.0, float(blocking_factor or 0.0)))

    score = params["base_group"] + params["w_gap"] * (1.0 - m_clamped / 100.0) + params["w_block"] * b_clamped
    score = max(params["min_score"], min(params["max_score"], score))
    return round(score, 2)


def map_error_type_to_action(
    dominant_error_type: Optional[str],
    course_id: int,
    topic_id: int,
    first_lesson_id: Optional[int] = None,
    first_exercise_id: Optional[int] = None,
    imbalance_direction: Optional[str] = None,
) -> dict[str, Any]:
    """
    Ánh xạ nhóm lỗi sai chiếm ưu thế `dominant_error_type` (và chiều lệch kỹ năng nếu có)
    sang hành động học tập cụ thể + URL đích tương ứng.
    """
    err = dominant_error_type if dominant_error_type in ERROR_TYPES else None

    if imbalance_direction == "theory_strong_code_weak" and first_exercise_id is not None:
        return {
            "action_type": "coding_lab",
            "action_label": "Thực hành Gõ Code trên Coding Lab",
            "action_url": f"/courses/{course_id}/topics/{topic_id}/coding/{first_exercise_id}",
            "secondary_label": "Smart Practice theo lỗi",
            "secondary_url": f"/courses/{course_id}/topics/{topic_id}/smart-practice" + (f"?error_type={err}" if err else ""),
            "advice_vi": "ưu tiên làm bài tập Gõ Code trên Coding Lab để kéo M_code vượt sàn 65%",
        }

    if imbalance_direction == "code_strong_theory_weak" and first_lesson_id is not None and err in (None, "concept"):
        return {
            "action_type": "lesson",
            "action_label": "Ôn lại Bài giảng Lý thuyết & Smart Practice",
            "action_url": f"/courses/{course_id}/lessons/{first_lesson_id}",
            "secondary_label": "Smart Practice Lý thuyết",
            "secondary_url": f"/courses/{course_id}/topics/{topic_id}/smart-practice?error_type=concept",
            "advice_vi": "đọc lại bài giảng lý thuyết và luyện câu hỏi khái niệm để kéo M_th vượt sàn 60%",
        }

    if err is None:
        return {
            "action_type": "smart_practice",
            "action_label": "Luyện tập Smart Practice củng cố",
            "action_url": f"/courses/{course_id}/topics/{topic_id}/smart-practice",
            "secondary_label": "Xem bài giảng",
            "secondary_url": f"/courses/{course_id}/lessons/{first_lesson_id}" if first_lesson_id else f"/courses/{course_id}/topics/{topic_id}/quiz",
            "advice_vi": "làm gói Smart Practice tập trung vào các câu hỏi còn yếu của chủ đề",
        }

    strategy = ERROR_ACTION_STRATEGIES[err]
    if err == "concept" and first_lesson_id is not None:
        primary_url = f"/courses/{course_id}/lessons/{first_lesson_id}"
        secondary_label = f"Smart Practice ({ERROR_TYPE_SHORT_LABELS[err]})"
        secondary_url = f"/courses/{course_id}/topics/{topic_id}/smart-practice?error_type={err}"
    elif err == "application" and first_exercise_id is not None:
        primary_url = f"/courses/{course_id}/topics/{topic_id}/coding/{first_exercise_id}"
        secondary_label = f"Smart Practice ({ERROR_TYPE_SHORT_LABELS[err]})"
        secondary_url = f"/courses/{course_id}/topics/{topic_id}/smart-practice?error_type={err}"
    else:
        primary_url = f"/courses/{course_id}/topics/{topic_id}/smart-practice?error_type={err}"
        secondary_label = "Coding Lab" if first_exercise_id else "Ôn bài giảng"
        secondary_url = (
            f"/courses/{course_id}/topics/{topic_id}/coding/{first_exercise_id}"
            if first_exercise_id
            else (f"/courses/{course_id}/lessons/{first_lesson_id}" if first_lesson_id else f"/courses/{course_id}/topics/{topic_id}/quiz")
        )

    return {
        "action_type": strategy["action_type"],
        "action_label": strategy["action_label"],
        "action_url": primary_url,
        "secondary_label": secondary_label,
        "secondary_url": secondary_url,
        "advice_vi": strategy["advice_vi"],
    }


def _are_prerequisites_stable(
    direct_parent_ids: list[int],
    all_graph_topics: dict[int, dict[str, Any]],
) -> bool:
    """
    Kiểm tra các chủ đề tiên quyết trực tiếp đã ổn định để mở khóa chủ đề mới trên DAG:
    - Không có tiên quyết => hợp lệ mở khóa ngay.
    - Có tiên quyết => mọi cha trực tiếp đều đã bắt đầu làm bài (không ở trạng thái `not_started` hay `weak`),
      không mang `root_gap`/`local_gap`, và đạt `mastered` hoặc đang tiến bộ ổn (`effective_m >= 50` hoặc `observed_m >= 65`).
    """
    if not direct_parent_ids:
        return True

    for pid in direct_parent_ids:
        parent_prof = all_graph_topics.get(pid)
        if not parent_prof:
            continue
        pm = parent_prof["mastery"]
        pg = parent_prof["gap"]
        status = pm.get("mastery_status", "not_started")
        if status in ("not_started", "weak"):
            return False
        if pg.get("gap_type") in ("root_gap", "local_gap"):
            return False
        if status != "mastered":
            eff = float(pm.get("effective_m", 0.0) or 0.0)
            obs = float(pm.get("observed_m", 0.0) or 0.0)
            if eff < 50.0 and obs < 65.0:
                return False
    return True


def _format_topic_label(topic_obj: Topic, course_code: str, current_course_id: int) -> str:
    prefix = f"{course_code}:{topic_obj.code}" if (course_code and topic_obj.course_id != current_course_id) else topic_obj.code
    return f"{prefix} – {topic_obj.title}"


def generate_course_recommendations(
    db: Session,
    student_id: int,
    course_id: int,
    limit: int = 3,
    course_profile: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """
    Sinh danh sách đề xuất học tập có giải thích xếp hạng theo công thức PS(t) 4 tầng
    và trả về Top-`limit` (mặc định Top-3) ưu tiên nhất cho sinh viên trong một khóa học.
    """
    course = db.get(Course, course_id)
    if course is None:
        raise ValueError(f"Không tìm thấy khóa học id={course_id}.")

    profile = course_profile or analyze_student_course_gaps(db, student_id=student_id, course_id=course_id)
    course_topics_map = profile["topics"]
    all_graph_topics = profile["all_graph_topics"]
    thresholds = profile["thresholds"]

    if not course_topics_map:
        return {
            "course_id": course.id,
            "course_code": course.code,
            "course_title": course.title,
            "top_recommendations": [],
            "all_recommendations": [],
            "tier_counts": {1: 0, 2: 0, 3: 0, 4: 0},
        }

    # Tải nhanh bài giảng đầu tiên, bài tập code đầu tiên và số câu từng sai của từng chủ đề liên quan
    all_tids = list(all_graph_topics.keys())
    first_lesson_by_topic: dict[int, int] = {}
    for l_row in (
        db.query(Lesson.id, Lesson.topic_id)
        .filter(Lesson.topic_id.in_(all_tids))
        .order_by(Lesson.order_index.asc(), Lesson.id.asc())
        .all()
    ):
        first_lesson_by_topic.setdefault(l_row.topic_id, l_row.id)

    first_exercise_by_topic: dict[int, int] = {}
    for ex_row in (
        db.query(CodingExercise.id, CodingExercise.topic_id)
        .filter(CodingExercise.topic_id.in_(all_tids))
        .order_by(CodingExercise.difficulty_weight.asc(), CodingExercise.id.asc())
        .all()
    ):
        first_exercise_by_topic.setdefault(ex_row.topic_id, ex_row.id)

    failed_items_by_topic: dict[int, int] = {tid: 0 for tid in all_tids}
    unresolved_items_by_topic: dict[int, int] = {tid: 0 for tid in all_tids}
    for st in (
        db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            StudentItemState.topic_id.in_(all_tids),
        )
        .all()
    ):
        if (st.fail_count or 0) > 0 or not st.last_is_correct:
            failed_items_by_topic[st.topic_id] = failed_items_by_topic.get(st.topic_id, 0) + 1
            if not st.last_is_correct:
                unresolved_items_by_topic[st.topic_id] = unresolved_items_by_topic.get(st.topic_id, 0) + 1

    candidates: list[dict[str, Any]] = []
    # Ghi nhận các chủ đề đã được xếp vào Tầng 1 (tránh trùng lặp 1 chủ đề ở nhiều tầng)
    tier1_root_targets: dict[int, list[str]] = {}
    tier1_mini_check_targets: dict[int, list[str]] = {}

    for tid, prof in course_topics_map.items():
        t_obj: Topic = prof["topic"]
        t_label = _format_topic_label(t_obj, prof["course_code"], course_id)
        g = prof["gap"]

        if g["gap_type"] == "root_gap" and g["root_gap_topic_id"] is not None:
            root_id = g["root_gap_topic_id"]
            tier1_root_targets.setdefault(root_id, []).append(t_label)

        if g["needs_mini_check"]:
            for mc_id in g["mini_check_topic_ids"]:
                tier1_mini_check_targets.setdefault(mc_id, []).append(t_label)

    added_keys: set[tuple[int, str]] = set()

    # -----------------------------------------------------------------------
    # TẦNG 1 [70..100]: Khắc phục Root Gap & Đề xuất Mini-Check (C(u) < 0.50)
    # -----------------------------------------------------------------------
    for root_id, affected_labels in tier1_root_targets.items():
        r_prof = all_graph_topics.get(root_id)
        if not r_prof:
            continue
        rt: Topic = r_prof["topic"]
        rm = r_prof["mastery"]
        rg = r_prof["gap"]

        ps = compute_priority_score(1, rm["effective_m"], rg["blocking_factor"])
        dom_err = rm["dominant_error_type"]
        err_label = ERROR_TYPE_LABELS.get(dom_err) if dom_err else None
        action_info = map_error_type_to_action(
            dominant_error_type=dom_err,
            course_id=rt.course_id,
            topic_id=rt.id,
            first_lesson_id=first_lesson_by_topic.get(rt.id),
            first_exercise_id=first_exercise_by_topic.get(rt.id),
            imbalance_direction=rm.get("imbalance_direction"),
        )
        root_label = _format_topic_label(rt, r_prof["course_code"], course_id)
        affected_str = ", ".join(affected_labels)

        explanation = (
            f"Ưu tiên Tầng 1 (Root Gap): Chủ đề gốc {root_label} đang chặn trực tiếp [{affected_str}] "
            f"(M = {rm['effective_m']}%, M_th = {rm['theory_m']}%, M_code = {rm['code_m']}%, "
            f"C = {rm['confidence_c']}, chỉ số chặn B = {rg['blocking_factor']}). "
        )
        if err_label:
            explanation += f"Nhóm lỗi chiếm ưu thế: {err_label} → Khuyến nghị {action_info['advice_vi']}."
        else:
            explanation += f"Khuyến nghị {action_info['advice_vi']} trước khi quay lại chủ đề nâng cao."

        candidates.append(
            {
                "tier": 1,
                "tier_label": TIER_META[1]["label"],
                "tier_short": TIER_META[1]["short_label"],
                "tier_badge": TIER_META[1]["badge_class"],
                "tier_border": TIER_META[1]["border_class"],
                "category": "root_gap",
                "priority_score": ps,
                "topic_id": rt.id,
                "course_id": rt.course_id,
                "course_code": r_prof["course_code"],
                "topic_code": rt.code,
                "topic_title": rt.title,
                "is_external_prerequisite": rt.course_id != course_id,
                "topo_rank": rg["topo_rank"],
                "effective_m": rm["effective_m"],
                "theory_m": rm["theory_m"],
                "code_m": rm["code_m"],
                "confidence_c": rm["confidence_c"],
                "blocking_factor": rg["blocking_factor"],
                "dominant_error_type": dom_err,
                "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(dom_err) if dom_err else None,
                "action_type": action_info["action_type"],
                "action_label": action_info["action_label"],
                "action_url": action_info["action_url"],
                "secondary_label": action_info["secondary_label"],
                "secondary_url": action_info["secondary_url"],
                "explanation_vi": explanation,
                "affected_topics": affected_labels,
            }
        )
        added_keys.add((rt.id, "root_gap"))

    for mc_id, affected_labels in tier1_mini_check_targets.items():
        if (mc_id, "root_gap") in added_keys:
            continue
        mc_prof = all_graph_topics.get(mc_id)
        if not mc_prof:
            continue
        mt: Topic = mc_prof["topic"]
        mm = mc_prof["mastery"]
        mg = mc_prof["gap"]

        ps = compute_priority_score(1, mm["effective_m"], mg["blocking_factor"])
        mc_label = _format_topic_label(mt, mc_prof["course_code"], course_id)
        affected_str = ", ".join(affected_labels)

        explanation = (
            f"Ưu tiên Tầng 1 (Mini-Check 4 câu): Chủ đề tiên quyết trực tiếp {mc_label} "
            f"chưa đủ độ tin cậy đánh giá (C = {mm['confidence_c']} < 0.50; M_th = {mm['theory_m']}%, "
            f"M_code = {mm['code_m']}%, B = {mg['blocking_factor']}) trong khi [{affected_str}] có kết quả thấp. "
            f"Hãy làm Mini-Check 4 câu tại {mt.code} để xác định có phải Root Gap hay không."
        )
        candidates.append(
            {
                "tier": 1,
                "tier_label": TIER_META[1]["label"],
                "tier_short": TIER_META[1]["short_label"],
                "tier_badge": TIER_META[1]["badge_class"],
                "tier_border": TIER_META[1]["border_class"],
                "category": "mini_check",
                "priority_score": ps,
                "topic_id": mt.id,
                "course_id": mt.course_id,
                "course_code": mc_prof["course_code"],
                "topic_code": mt.code,
                "topic_title": mt.title,
                "is_external_prerequisite": mt.course_id != course_id,
                "topo_rank": mg["topo_rank"],
                "effective_m": mm["effective_m"],
                "theory_m": mm["theory_m"],
                "code_m": mm["code_m"],
                "confidence_c": mm["confidence_c"],
                "blocking_factor": mg["blocking_factor"],
                "dominant_error_type": mm["dominant_error_type"],
                "dominant_error_short": (
                    ERROR_TYPE_SHORT_LABELS.get(mm["dominant_error_type"]) if mm["dominant_error_type"] else None
                ),
                "action_type": "mini_check",
                "action_label": f"Làm Mini-Check 4 câu ({mt.code})",
                "action_url": f"/courses/{mt.course_id}/topics/{mt.id}/mini-check",
                "secondary_label": "Xem bài giảng",
                "secondary_url": (
                    f"/courses/{mt.course_id}/lessons/{first_lesson_by_topic[mt.id]}"
                    if mt.id in first_lesson_by_topic
                    else f"/courses/{mt.course_id}"
                ),
                "explanation_vi": explanation,
                "affected_topics": affected_labels,
            }
        )
        added_keys.add((mt.id, "mini_check"))

    tier1_topic_ids = {c["topic_id"] for c in candidates}

    # -----------------------------------------------------------------------
    # TẦNG 2 [55..69], TẦNG 3 [40..54], TẦNG 4 [20..39] trên các chủ đề của khóa
    # -----------------------------------------------------------------------
    conf_threshold = float(thresholds.get("confidence_threshold", 0.75))
    th_floor = float(thresholds.get("theory_floor", 60.0))
    cd_floor = float(thresholds.get("code_floor", 65.0))

    for tid, prof in sorted(course_topics_map.items(), key=lambda kv: kv[1]["gap"]["topo_rank"]):
        if tid in tier1_topic_ids:
            continue

        t_obj: Topic = prof["topic"]
        m = prof["mastery"]
        g = prof["gap"]
        status = m["mastery_status"]
        dom_err = m["dominant_error_type"]
        err_label = ERROR_TYPE_LABELS.get(dom_err) if dom_err else None
        t_label = _format_topic_label(t_obj, prof["course_code"], course_id)

        # Nếu chủ đề này đang bị chặn bởi Root Gap ở tổ tiên (đã có khuyến nghị Tầng 1 cho tổ tiên),
        # không khuyến nghị làm lại chủ đề này ở tầng thấp hơn để tránh nhiễu lộ trình.
        if g["gap_type"] == "root_gap":
            continue

        # --- TẦNG 2 [55..69]: Chạm trần câu cũ (is_rote_capped) HOẶC thiếu độ tin cậy C(t) < 0.75 ---
        is_rote_capped = bool(m.get("is_rote_capped", False))
        is_low_conf_reassess = (
            m["total_unique_items"] > 0
            and status != "mastered"
            and m["confidence_c"] < conf_threshold
            and g["gap_type"] not in ("local_gap", "skill_imbalance")
        )

        if is_rote_capped or is_low_conf_reassess:
            ps = compute_priority_score(2, m["effective_m"], g["blocking_factor"])
            category = "reassessment_rote_cap" if is_rote_capped else "reassessment_low_confidence"
            if is_rote_capped:
                explanation = (
                    f"Ưu tiên Tầng 2 (Re-assessment câu mới): Chủ đề {t_label} đang chạm trần chiết khấu câu cũ "
                    f"(e_q <= 0.7407; M = {m['effective_m']}%, M_th = {m['theory_m']}%, M_code = {m['code_m']}%, "
                    f"C = {m['confidence_c']}, B = {g['blocking_factor']}). "
                    f"Làm lặp câu cũ không thể đạt Thành thạo — hãy làm Re-assessment bằng câu hỏi & bài code mới."
                )
            else:
                explanation = (
                    f"Ưu tiên Tầng 2 (Re-assessment nâng độ tin cậy): Chủ đề {t_label} mới đạt độ tin cậy "
                    f"C = {m['confidence_c']} < {conf_threshold} (M = {m['effective_m']}%, M_th = {m['theory_m']}%, "
                    f"M_code = {m['code_m']}%, B = {g['blocking_factor']}). "
                    f"Hãy làm Re-assessment bằng câu hỏi mới chưa gặp để xác nhận năng lực thực chất."
                )
            if err_label:
                explanation += f" Lưu ý nhóm lỗi lịch sử: {err_label}."

            candidates.append(
                {
                    "tier": 2,
                    "tier_label": TIER_META[2]["label"],
                    "tier_short": TIER_META[2]["short_label"],
                    "tier_badge": TIER_META[2]["badge_class"],
                    "tier_border": TIER_META[2]["border_class"],
                    "category": category,
                    "priority_score": ps,
                    "topic_id": t_obj.id,
                    "course_id": t_obj.course_id,
                    "course_code": prof["course_code"],
                    "topic_code": t_obj.code,
                    "topic_title": t_obj.title,
                    "is_external_prerequisite": False,
                    "topo_rank": g["topo_rank"],
                    "effective_m": m["effective_m"],
                    "theory_m": m["theory_m"],
                    "code_m": m["code_m"],
                    "confidence_c": m["confidence_c"],
                    "blocking_factor": g["blocking_factor"],
                    "dominant_error_type": dom_err,
                    "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(dom_err) if dom_err else None,
                    "action_type": "reassessment",
                    "action_label": f"Làm Re-assessment câu mới ({t_obj.code})",
                    "action_url": f"/courses/{t_obj.course_id}/topics/{t_obj.id}/reassessment",
                    "secondary_label": "Smart Practice theo lỗi",
                    "secondary_url": f"/courses/{t_obj.course_id}/topics/{t_obj.id}/smart-practice"
                    + (f"?error_type={dom_err}" if dom_err else ""),
                    "explanation_vi": explanation,
                    "affected_topics": [],
                }
            )
            continue

        # --- TẦNG 3 [40..54]: Củng cố Local Gap / Skill Imbalance (vướng sàn kép M_th < 60 hoặc M_code < 65) ---
        violates_dual_floor = (
            m["total_unique_items"] > 0
            and status != "mastered"
            and (m["theory_m"] < th_floor or m["code_m"] < cd_floor)
        )
        if g["gap_type"] in ("local_gap", "skill_imbalance") or violates_dual_floor:
            ps = compute_priority_score(3, m["effective_m"], g["blocking_factor"])
            category = g["gap_type"] if g["gap_type"] in ("local_gap", "skill_imbalance") else "skill_imbalance"
            action_info = map_error_type_to_action(
                dominant_error_type=dom_err,
                course_id=t_obj.course_id,
                topic_id=t_obj.id,
                first_lesson_id=first_lesson_by_topic.get(t_obj.id),
                first_exercise_id=first_exercise_by_topic.get(t_obj.id),
                imbalance_direction=m.get("imbalance_direction"),
            )
            if category == "skill_imbalance":
                floor_note = (
                    f"Lệch kỹ năng / vướng sàn kép (M_th = {m['theory_m']}% vs sàn {th_floor:g}%, "
                    f"M_code = {m['code_m']}% vs sàn {cd_floor:g}%)"
                )
            else:
                floor_note = (
                    f"Lỗ hổng cục bộ Local Gap (các tiên quyết đã ổn; M = {m['effective_m']}%, "
                    f"M_th = {m['theory_m']}%, M_code = {m['code_m']}%)"
                )

            explanation = (
                f"Ưu tiên Tầng 3: Chủ đề {t_label} đang gặp {floor_note}, "
                f"độ tin cậy C = {m['confidence_c']}, chỉ số chặn B = {g['blocking_factor']}. "
            )
            if err_label:
                explanation += f"Nhóm lỗi chiếm ưu thế: {err_label} → Khuyến nghị {action_info['advice_vi']}."
            else:
                explanation += f"Khuyến nghị {action_info['advice_vi']}."

            candidates.append(
                {
                    "tier": 3,
                    "tier_label": TIER_META[3]["label"],
                    "tier_short": TIER_META[3]["short_label"],
                    "tier_badge": TIER_META[3]["badge_class"],
                    "tier_border": TIER_META[3]["border_class"],
                    "category": category,
                    "priority_score": ps,
                    "topic_id": t_obj.id,
                    "course_id": t_obj.course_id,
                    "course_code": prof["course_code"],
                    "topic_code": t_obj.code,
                    "topic_title": t_obj.title,
                    "is_external_prerequisite": False,
                    "topo_rank": g["topo_rank"],
                    "effective_m": m["effective_m"],
                    "theory_m": m["theory_m"],
                    "code_m": m["code_m"],
                    "confidence_c": m["confidence_c"],
                    "blocking_factor": g["blocking_factor"],
                    "dominant_error_type": dom_err,
                    "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(dom_err) if dom_err else None,
                    "action_type": action_info["action_type"],
                    "action_label": action_info["action_label"],
                    "action_url": action_info["action_url"],
                    "secondary_label": action_info["secondary_label"],
                    "secondary_url": action_info["secondary_url"],
                    "explanation_vi": explanation,
                    "affected_topics": [],
                }
            )
            continue

        # --- TẦNG 4 [20..39]: Mở khóa chủ đề mới hợp lệ trên DAG & Nhắc ôn tập câu từng sai ---
        if status == "not_started":
            if _are_prerequisites_stable(g["direct_parent_ids"], all_graph_topics):
                ps = compute_priority_score(4, m["effective_m"], g["blocking_factor"])
                first_lid = first_lesson_by_topic.get(t_obj.id)
                action_url = (
                    f"/courses/{t_obj.course_id}/lessons/{first_lid}"
                    if first_lid
                    else f"/courses/{t_obj.course_id}/topics/{t_obj.id}/quiz"
                )
                explanation = (
                    f"Ưu tiên Tầng 4 (Mở khóa chủ đề mới): Các chủ đề tiên quyết của {t_label} đã ổn định "
                    f"(M = {m['effective_m']}%, M_th = {m['theory_m']}%, M_code = {m['code_m']}%, "
                    f"C = {m['confidence_c']}, B = {g['blocking_factor']}). "
                    f"Sẵn sàng mở khóa bài giảng lý thuyết và làm bài tập của {t_obj.code}."
                )
                candidates.append(
                    {
                        "tier": 4,
                        "tier_label": TIER_META[4]["label"],
                        "tier_short": TIER_META[4]["short_label"],
                        "tier_badge": TIER_META[4]["badge_class"],
                        "tier_border": TIER_META[4]["border_class"],
                        "category": "unlock_new_topic",
                        "priority_score": ps,
                        "topic_id": t_obj.id,
                        "course_id": t_obj.course_id,
                        "course_code": prof["course_code"],
                        "topic_code": t_obj.code,
                        "topic_title": t_obj.title,
                        "is_external_prerequisite": False,
                        "topo_rank": g["topo_rank"],
                        "effective_m": m["effective_m"],
                        "theory_m": m["theory_m"],
                        "code_m": m["code_m"],
                        "confidence_c": m["confidence_c"],
                        "blocking_factor": g["blocking_factor"],
                        "dominant_error_type": None,
                        "dominant_error_short": None,
                        "action_type": "unlock_topic",
                        "action_label": f"Bắt đầu học {t_obj.code}",
                        "action_url": action_url,
                        "secondary_label": "Làm Topic Quiz",
                        "secondary_url": f"/courses/{t_obj.course_id}/topics/{t_obj.id}/quiz",
                        "explanation_vi": explanation,
                        "affected_topics": [],
                    }
                )
        elif failed_items_by_topic.get(t_obj.id, 0) > 0:
            failed_cnt = failed_items_by_topic[t_obj.id]
            unresolved_cnt = unresolved_items_by_topic.get(t_obj.id, 0)
            ps = compute_priority_score(4, m["effective_m"], g["blocking_factor"])
            explanation = (
                f"Ưu tiên Tầng 4 (Nhắc ôn tập Sổ tay Lỗi sai): Chủ đề {t_label} có {failed_cnt} câu/bài từng sai "
                f"({unresolved_cnt} mục chưa khắc phục; M = {m['effective_m']}%, M_th = {m['theory_m']}%, "
                f"M_code = {m['code_m']}%, C = {m['confidence_c']}, B = {g['blocking_factor']}). "
                f"Hãy ôn lại trong Sổ tay Lỗi sai để duy trì trí nhớ dài hạn (Leitner)."
            )
            candidates.append(
                {
                    "tier": 4,
                    "tier_label": TIER_META[4]["label"],
                    "tier_short": TIER_META[4]["short_label"],
                    "tier_badge": TIER_META[4]["badge_class"],
                    "tier_border": TIER_META[4]["border_class"],
                    "category": "error_notebook_review",
                    "priority_score": ps,
                    "topic_id": t_obj.id,
                    "course_id": t_obj.course_id,
                    "course_code": prof["course_code"],
                    "topic_code": t_obj.code,
                    "topic_title": t_obj.title,
                    "is_external_prerequisite": False,
                    "topo_rank": g["topo_rank"],
                    "effective_m": m["effective_m"],
                    "theory_m": m["theory_m"],
                    "code_m": m["code_m"],
                    "confidence_c": m["confidence_c"],
                    "blocking_factor": g["blocking_factor"],
                    "dominant_error_type": dom_err,
                    "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(dom_err) if dom_err else None,
                    "action_type": "error_notebook",
                    "action_label": f"Ôn lại {failed_cnt} câu từng sai ({t_obj.code})",
                    "action_url": f"/student/error-notebook?course_id={t_obj.course_id}",
                    "secondary_label": "Smart Practice",
                    "secondary_url": f"/courses/{t_obj.course_id}/topics/{t_obj.id}/smart-practice",
                    "explanation_vi": explanation,
                    "affected_topics": [],
                }
            )

    # Sắp xếp giảm dần theo PS(t), tie-breaker theo tầng tăng dần và thứ tự Topo tăng dần
    candidates.sort(key=lambda item: (-item["priority_score"], item["tier"], item["topo_rank"], item["topic_id"]))

    tier_counts = {1: 0, 2: 0, 3: 0, 4: 0}
    for idx, item in enumerate(candidates, start=1):
        item["rank"] = idx
        tier_counts[item["tier"]] = tier_counts.get(item["tier"], 0) + 1

    top_k = max(1, int(limit))
    return {
        "course_id": course.id,
        "course_code": course.code,
        "course_title": course.title,
        "top_recommendations": candidates[:top_k],
        "all_recommendations": candidates,
        "tier_counts": tier_counts,
    }
