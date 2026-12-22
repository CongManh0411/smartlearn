"""
Dịch vụ Phân tích Dữ liệu Học tập & Chẩn đoán Lớp học cho Dashboard Sinh viên và Giảng viên – Chặng 6.

Bám sát Mục 5.4, 5.6, 5.7 Đề xuất Đề tài SmartLearn:
1. Dashboard Sinh viên (`get_student_analytics`):
   - Bản đồ cây chủ đề 3 màu (+ Xám chưa kiểm tra):
     + Đỏ: Cần củng cố / Root Gap / Local Gap
     + Vàng: Đang tiến bộ / Lệch kỹ năng
     + Xanh lá: Thành thạo (vượt sàn kép M >= 75, C >= 0.75, M_th >= 60, M_code >= 65)
     + Xám: Chưa kiểm tra
     hiển thị song song 2 thanh Lý thuyết `M_th(t)` & Thực hành Code `M_code(t)`, độ tin cậy `C(t)` và tiến độ đọc `P(t)`.
   - Dữ liệu biểu đồ đường (`Chart.js` Line Chart) tiến bộ theo thời gian từ `mastery_snapshots` (`M_th`, `M_code`, `M(t)`).
   - Dữ liệu biểu đồ phân bố 5 nhóm lỗi sai (`Concept`, `Syntax`, `Logic`, `Code Tracing`, `Application`).
   - Thống kê nhắc lịch ôn tập Leitner 4 hộp đến hạn hôm nay (`next_review_at <= now`).
2. Dashboard Giảng viên Chẩn đoán Lớp học (`get_instructor_course_analytics`):
   - Tỷ lệ hoàn thành bài giảng `P(t)` trung bình và tỷ lệ hoàn thành Diagnostic Test của lớp.
   - Biểu đồ cột nhóm (`Chart.js` Grouped Bar) so sánh trung bình `M_th(t)` vs. `M_code(t)` theo từng chủ đề.
   - Cảnh báo chủ đề có tỷ lệ `Root Gap` / `Local Gap` cao nhất kèm số lượng sinh viên đang bị chặn.
   - Phân bố 05 nhóm lỗi sai của cả lớp kèm gợi ý trọng tâm cần chữa trước giờ lên lớp.
   - Bảng tổng hợp từng sinh viên trong lớp (`P`, `M_th`, `M_code`, `M`, số `Root Gap`, nhóm lỗi chiếm ưu thế).
"""

from __future__ import annotations

from collections import OrderedDict
from typing import Any, Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models import (
    AssessmentAttempt,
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
    TopicPrerequisite,
    User,
)
from app.services.dag_validator import (
    compute_blocking_factors,
    get_descendants,
    topological_sort,
)
from app.services.gap_detector import analyze_student_course_gaps
from app.services.leitner_service import get_student_leitner_summary, is_leitner_due
from app.services.mastery_engine import load_mastery_thresholds
from app.services.progress_service import get_course_progress
from app.services.quiz_grader import ERROR_TYPE_LABELS, ERROR_TYPE_SHORT_LABELS

ATTEMPT_MODE_SHORT_LABELS: dict[str, str] = {
    "diagnostic": "Diagnostic",
    "topic_quiz": "Quiz",
    "reassessment": "Re-assess",
    "smart_practice": "Practice",
    "mini_check": "Mini-Check",
    "coding_lab": "Coding",
}

TOPIC_MAP_COLOR_META: dict[str, dict[str, str]] = {
    "red": {
        "label": "Đỏ – Cần củng cố / Root Gap",
        "short_label": "Cần củng cố / Root Gap",
        "border_class": "border-danger",
        "badge_class": "bg-danger text-white",
        "card_bg_class": "bg-danger-subtle bg-opacity-10",
    },
    "yellow": {
        "label": "Vàng – Đang tiến bộ",
        "short_label": "Đang tiến bộ",
        "border_class": "border-warning",
        "badge_class": "bg-warning text-dark",
        "card_bg_class": "bg-warning-subtle bg-opacity-10",
    },
    "green": {
        "label": "Xanh lá – Thành thạo",
        "short_label": "Thành thạo",
        "border_class": "border-success",
        "badge_class": "bg-success text-white",
        "card_bg_class": "bg-success-subtle bg-opacity-10",
    },
    "gray": {
        "label": "Xám – Chưa kiểm tra",
        "short_label": "Chưa kiểm tra",
        "border_class": "border-secondary",
        "badge_class": "bg-secondary text-white",
        "card_bg_class": "bg-light",
    },
}

INSTRUCTOR_ERROR_TEACHING_ADVICE: dict[str, str] = {
    "concept": "Ôn nhanh bản chất lý thuyết, phân biệt khái niệm cốt lõi và đặt câu hỏi phản biện đầu giờ.",
    "syntax": "Chữa trực tiếp các lỗi cú pháp phổ biến trên bảng/máy chiếu (thụt lề, dấu `:`, tham số `self`, `__init__`).",
    "logic": "Phân tích kỹ điều kiện biên `if/else`, cận `range()` và vị trí đặt `return` qua ví dụ đối chiếu.",
    "code_tracing": "Hướng dẫn cả lớp lập bảng theo dõi biến từng bước (dry-run trace table) qua vòng lặp / lời gọi hàm.",
    "application": "Làm mẫu quy trình tách bài toán thành các bước nhỏ và lắp ghép hàm / lớp hoàn chỉnh trên Coding Lab.",
}


def resolve_topic_map_color(mastery_status: str, gap_type: str) -> str:
    """
    Phân loại màu cho Bản đồ cây chủ đề của Sinh viên:
    - `green`: Đã đạt Thành thạo (`mastered`)
    - `gray`: Chưa kiểm tra (`not_started`)
    - `red`: Đang yếu (`weak`) hoặc phát hiện `root_gap` / `local_gap`
    - `yellow`: Đang tiến bộ (`in_progress` / `skill_imbalance`)
    """
    if mastery_status == "mastered":
        return "green"
    if mastery_status == "not_started":
        return "gray"
    if mastery_status == "weak" or gap_type in ("root_gap", "local_gap"):
        return "red"
    return "yellow"


def _resolve_state_error_type(
    st: StudentItemState,
    questions_map: dict[int, Question],
    exercises_map: dict[int, CodingExercise],
) -> str:
    if st.last_error_type in ERROR_TYPES:
        return st.last_error_type
    if st.item_type == "question" and st.question_id in questions_map:
        q_err = questions_map[st.question_id].primary_error_type
        if q_err in ERROR_TYPES:
            return q_err
        return "concept"
    if st.item_type == "coding_exercise" and st.exercise_id in exercises_map:
        ex_err = exercises_map[st.exercise_id].primary_error_type
        if ex_err in ERROR_TYPES:
            return ex_err
        return "application"
    return "concept"


# ---------------------------------------------------------------------------
# 1. STUDENT ANALYTICS (Dashboard Sinh viên & GET /api/student/analytics)
# ---------------------------------------------------------------------------
def get_student_analytics(
    db: Session,
    student_id: int,
    course_id: Optional[int] = None,
) -> dict[str, Any]:
    """
    Tổng hợp toàn bộ dữ liệu phân tích học tập của Sinh viên (có thể lọc theo `course_id`):
    - Bản đồ cây chủ đề 3 màu (+ Xám) hiển thị song song `M_th(t)`, `M_code(t)`, `C(t)`, `P(t)`.
    - Chuỗi thời gian `timeline` & `chart_timeline` từ `mastery_snapshots` (`M_th`, `M_code`, `M(t)`).
    - Phân bố 5 nhóm lỗi sai (`error_distribution`).
    - Nhắc lịch ôn tập Leitner 4 hộp (`leitner`).
    """
    all_courses_map = {c.id: c for c in db.query(Course).order_by(Course.id.asc()).all()}

    enrolled_ids = {
        row[0]
        for row in db.query(CourseEnrollment.course_id)
        .filter(CourseEnrollment.student_id == student_id)
        .all()
    }
    state_topic_ids = {
        row[0]
        for row in db.query(StudentItemState.topic_id)
        .filter(StudentItemState.student_id == student_id)
        .all()
        if row[0] is not None
    }
    snap_topic_ids = {
        row[0]
        for row in db.query(MasterySnapshot.topic_id)
        .filter(MasterySnapshot.student_id == student_id)
        .all()
        if row[0] is not None
    }
    prog_lesson_ids = {
        row[0]
        for row in db.query(StudentLessonProgress.lesson_id)
        .filter(StudentLessonProgress.student_id == student_id, StudentLessonProgress.is_completed.is_(True))
        .all()
        if row[0] is not None
    }

    active_topic_ids = state_topic_ids | snap_topic_ids
    if prog_lesson_ids:
        lesson_tids = {
            row[0]
            for row in db.query(Lesson.topic_id).filter(Lesson.id.in_(prog_lesson_ids)).all()
            if row[0] is not None
        }
        active_topic_ids |= lesson_tids

    activity_course_ids: set[int] = set()
    if active_topic_ids:
        activity_course_ids = {
            row[0]
            for row in db.query(Topic.course_id).filter(Topic.id.in_(active_topic_ids)).all()
            if row[0] in all_courses_map
        }

    candidate_course_ids = sorted(cid for cid in (enrolled_ids | activity_course_ids) if cid in all_courses_map)
    available_courses = [
        {
            "course_id": cid,
            "code": all_courses_map[cid].code,
            "title": all_courses_map[cid].title,
            "is_enrolled": cid in enrolled_ids,
        }
        for cid in candidate_course_ids
    ]

    if course_id is not None:
        target_course_ids = [course_id] if course_id in all_courses_map else []
        if course_id in all_courses_map and all(c["course_id"] != course_id for c in available_courses):
            available_courses.append(
                {
                    "course_id": course_id,
                    "code": all_courses_map[course_id].code,
                    "title": all_courses_map[course_id].title,
                    "is_enrolled": course_id in enrolled_ids,
                }
            )
    else:
        target_course_ids = candidate_course_ids

    thresholds = load_mastery_thresholds(db)
    all_topics_map = {t.id: t for t in db.query(Topic).all()}
    prereq_rows = db.query(TopicPrerequisite).all()
    prereqs_by_topic: dict[int, list[str]] = {}
    for edge in prereq_rows:
        src = all_topics_map.get(edge.prerequisite_topic_id)
        dst = all_topics_map.get(edge.topic_id)
        if src and dst:
            if src.course_id == dst.course_id:
                lbl = src.code
            else:
                src_course = all_courses_map.get(src.course_id)
                lbl = f"{src_course.code}:{src.code}" if src_course else src.code
            prereqs_by_topic.setdefault(dst.id, []).append(lbl)

    # 1) Bản đồ cây chủ đề 3 màu (+ Xám)
    topic_map: list[dict[str, Any]] = []
    color_counts = {"green": 0, "yellow": 0, "red": 0, "gray": 0}
    root_gap_total = 0
    local_gap_total = 0
    imbalance_total = 0

    for cid in target_course_ids:
        c_obj = all_courses_map[cid]
        c_profile = analyze_student_course_gaps(db, student_id=student_id, course_id=cid, thresholds=thresholds)
        ordered_items = sorted(c_profile["topics"].values(), key=lambda x: x["gap"]["topo_rank"])
        for item in ordered_items:
            t_obj = item["topic"]
            m_info = item["mastery"]
            g_info = item["gap"]
            color_key = resolve_topic_map_color(m_info["mastery_status"], g_info["gap_type"])
            c_meta = TOPIC_MAP_COLOR_META[color_key]
            color_counts[color_key] += 1

            if g_info["gap_type"] == "root_gap":
                root_gap_total += 1
            elif g_info["gap_type"] == "local_gap":
                local_gap_total += 1
            elif g_info["gap_type"] == "skill_imbalance":
                imbalance_total += 1

            dom_err = m_info.get("dominant_error_type")
            topic_map.append(
                {
                    "course_id": c_obj.id,
                    "course_code": c_obj.code,
                    "course_title": c_obj.title,
                    "topic_id": t_obj.id,
                    "topic_code": t_obj.code,
                    "topic_title": t_obj.title,
                    "topo_rank": g_info["topo_rank"],
                    "prerequisites": sorted(prereqs_by_topic.get(t_obj.id, [])),
                    "color": color_key,
                    "color_label": c_meta["label"],
                    "color_short_label": c_meta["short_label"],
                    "border_class": c_meta["border_class"],
                    "badge_class": c_meta["badge_class"],
                    "card_bg_class": c_meta["card_bg_class"],
                    "theory_m": m_info["theory_m"],
                    "code_m": m_info["code_m"],
                    "raw_m": m_info["raw_m"],
                    "effective_m": m_info["effective_m"],
                    "confidence_c": m_info["confidence_c"],
                    "confidence_pct": round(float(m_info["confidence_c"]) * 100.0, 1),
                    "progress_p": m_info["progress_p"],
                    "mastery_status": m_info["mastery_status"],
                    "mastery_status_label": m_info["mastery_status_label"],
                    "gap_type": g_info["gap_type"],
                    "gap_type_label": g_info["gap_type_label"],
                    "gap_type_badge": g_info["gap_type_badge"],
                    "blocking_factor": g_info["blocking_factor"],
                    "dominant_error_type": dom_err,
                    "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(dom_err) if dom_err else None,
                    "root_gap_topic": item["root_gap_topic"],
                    "mini_check_targets": item["mini_check_targets"],
                    "explanation_vi": g_info["explanation_vi"],
                    "course_url": f"/courses/{c_obj.id}",
                    "quiz_url": f"/courses/{c_obj.id}/topics/{t_obj.id}/quiz",
                    "coding_url": f"/courses/{c_obj.id}/topics/{t_obj.id}/coding",
                    "smart_practice_url": f"/courses/{c_obj.id}/topics/{t_obj.id}/smart-practice",
                    "reassessment_url": f"/courses/{c_obj.id}/topics/{t_obj.id}/reassessment",
                }
            )

    target_topic_ids = [
        t.id for t in all_topics_map.values() if t.course_id in set(target_course_ids)
    ]

    # 2) Chuỗi tiến bộ theo thời gian từ `mastery_snapshots`
    snap_query = db.query(MasterySnapshot).filter(MasterySnapshot.student_id == student_id)
    if course_id is not None:
        if target_topic_ids:
            snap_query = snap_query.filter(MasterySnapshot.topic_id.in_(target_topic_ids))
        else:
            snap_query = snap_query.filter(MasterySnapshot.id == -1)
    elif target_topic_ids:
        snap_query = snap_query.filter(MasterySnapshot.topic_id.in_(target_topic_ids))

    snap_rows = snap_query.order_by(MasterySnapshot.recorded_at.asc(), MasterySnapshot.id.asc()).all()
    attempt_ids = list({s.attempt_id for s in snap_rows if s.attempt_id is not None})
    attempts_map = (
        {a.id: a for a in db.query(AssessmentAttempt).filter(AssessmentAttempt.id.in_(attempt_ids)).all()}
        if attempt_ids
        else {}
    )

    serialized_snapshots: list[dict[str, Any]] = []
    grouped_events: "OrderedDict[str, list[MasterySnapshot]]" = OrderedDict()
    for snap in snap_rows:
        t_obj = all_topics_map.get(snap.topic_id)
        c_obj = all_courses_map.get(t_obj.course_id) if t_obj else None
        serialized_snapshots.append(
            {
                "snapshot_id": snap.id,
                "attempt_id": snap.attempt_id,
                "course_id": c_obj.id if c_obj else None,
                "course_code": c_obj.code if c_obj else "",
                "topic_id": snap.topic_id,
                "topic_code": t_obj.code if t_obj else f"T#{snap.topic_id}",
                "progress_p": round(float(snap.progress_p or 0.0), 2),
                "theory_m": round(float(snap.theory_m or 0.0), 2),
                "code_m": round(float(snap.code_m or 0.0), 2),
                "confidence_c": round(float(snap.confidence_c or 0.0), 4),
                "raw_m": round(float(snap.raw_m or 0.0), 2),
                "effective_m": round(float(snap.effective_m or 0.0), 2),
                "mastery_status": snap.mastery_status,
                "gap_type": snap.gap_type,
                "dominant_error_type": snap.dominant_error_type,
                "recorded_at": snap.recorded_at.isoformat() if snap.recorded_at else None,
            }
        )
        group_key = f"attempt_{snap.attempt_id}" if snap.attempt_id is not None else f"snap_{snap.id}"
        grouped_events.setdefault(group_key, []).append(snap)

    timeline: list[dict[str, Any]] = []
    for step_idx, (_, group_snaps) in enumerate(grouped_events.items(), start=1):
        first_snap = group_snaps[0]
        att = attempts_map.get(first_snap.attempt_id) if first_snap.attempt_id is not None else None
        mode = att.mode if att else "snapshot"
        mode_short = ATTEMPT_MODE_SHORT_LABELS.get(mode, "Snapshot")
        t_codes = list(
            dict.fromkeys(
                all_topics_map[s.topic_id].code if s.topic_id in all_topics_map else f"T#{s.topic_id}"
                for s in group_snaps
            )
        )
        if len(t_codes) == 1:
            topic_str = t_codes[0]
        elif len(t_codes) <= 2:
            topic_str = ",".join(t_codes)
        else:
            topic_str = f"{t_codes[0]}..{t_codes[-1]} ({len(t_codes)} CĐ)"

        n_s = len(group_snaps)
        avg_th = round(sum(float(s.theory_m or 0.0) for s in group_snaps) / n_s, 2)
        avg_cd = round(sum(float(s.code_m or 0.0) for s in group_snaps) / n_s, 2)
        avg_eff = round(sum(float(s.effective_m or 0.0) for s in group_snaps) / n_s, 2)
        avg_raw = round(sum(float(s.raw_m or 0.0) for s in group_snaps) / n_s, 2)
        avg_c = round(sum(float(s.confidence_c or 0.0) for s in group_snaps) / n_s, 4)

        timeline.append(
            {
                "step": step_idx,
                "attempt_id": first_snap.attempt_id,
                "mode": mode,
                "mode_label": mode_short,
                "topic_codes": t_codes,
                "label": f"#{step_idx} {mode_short} ({topic_str})",
                "theory_m": avg_th,
                "code_m": avg_cd,
                "effective_m": avg_eff,
                "raw_m": avg_raw,
                "confidence_c": avg_c,
                "recorded_at": first_snap.recorded_at.isoformat() if first_snap.recorded_at else None,
            }
        )

    chart_timeline = {
        "labels": [pt["label"] for pt in timeline],
        "theory_m": [pt["theory_m"] for pt in timeline],
        "code_m": [pt["code_m"] for pt in timeline],
        "effective_m": [pt["effective_m"] for pt in timeline],
    }

    # 3) Phân bố 5 nhóm lỗi sai của Sinh viên
    err_state_query = db.query(StudentItemState).filter(
        StudentItemState.student_id == student_id,
        or_(
            StudentItemState.fail_count > 0,
            StudentItemState.last_is_correct.is_(False),
        ),
    )
    if course_id is not None:
        if target_topic_ids:
            err_state_query = err_state_query.filter(StudentItemState.topic_id.in_(target_topic_ids))
        else:
            err_state_query = err_state_query.filter(StudentItemState.id == -1)

    err_states = err_state_query.all()
    q_ids = [s.question_id for s in err_states if s.question_id is not None]
    ex_ids = [s.exercise_id for s in err_states if s.exercise_id is not None]
    q_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(q_ids)).all()} if q_ids else {}
    ex_map = {ex.id: ex for ex in db.query(CodingExercise).filter(CodingExercise.id.in_(ex_ids)).all()} if ex_ids else {}

    item_counts: dict[str, int] = {e: 0 for e in ERROR_TYPES}
    fail_occurrences: dict[str, int] = {e: 0 for e in ERROR_TYPES}
    for st in err_states:
        resolved = _resolve_state_error_type(st, q_map, ex_map)
        item_counts[resolved] += 1
        fail_occurrences[resolved] += max(1, int(st.fail_count or 0))

    total_err_items = sum(item_counts.values())
    total_err_occ = sum(fail_occurrences.values())
    dominant_err: Optional[str] = None
    if total_err_items > 0:
        dominant_err = max(
            ERROR_TYPES,
            key=lambda e: (fail_occurrences[e], item_counts[e]),
        )

    error_distribution = {
        "keys": list(ERROR_TYPES),
        "labels": [ERROR_TYPE_SHORT_LABELS[e] for e in ERROR_TYPES],
        "full_labels": [ERROR_TYPE_LABELS[e] for e in ERROR_TYPES],
        "item_counts": item_counts,
        "fail_occurrences": fail_occurrences,
        "values": [item_counts[e] for e in ERROR_TYPES],
        "occurrence_values": [fail_occurrences[e] for e in ERROR_TYPES],
        "total_error_items": total_err_items,
        "total_fail_occurrences": total_err_occ,
        "dominant_error_type": dominant_err,
        "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(dominant_err) if dominant_err else None,
        "dominant_error_label": ERROR_TYPE_LABELS.get(dominant_err) if dominant_err else None,
    }

    # 4) Thẻ nhắc lịch ôn tập Leitner 4 hộp
    leitner_info = get_student_leitner_summary(db, student_id=student_id, course_id=course_id)

    n_topics = len(topic_map)
    avg_th_all = round(sum(t["theory_m"] for t in topic_map) / n_topics, 2) if n_topics else 0.0
    avg_cd_all = round(sum(t["code_m"] for t in topic_map) / n_topics, 2) if n_topics else 0.0
    avg_eff_all = round(sum(t["effective_m"] for t in topic_map) / n_topics, 2) if n_topics else 0.0
    avg_p_all = round(sum(t["progress_p"] for t in topic_map) / n_topics, 2) if n_topics else 0.0

    return {
        "student_id": student_id,
        "course_filter_id": course_id,
        "available_courses": available_courses,
        "thresholds": thresholds,
        "overview": {
            "total_topics": n_topics,
            "green_mastered_count": color_counts["green"],
            "yellow_in_progress_count": color_counts["yellow"],
            "red_alert_count": color_counts["red"],
            "gray_not_started_count": color_counts["gray"],
            "root_gap_count": root_gap_total,
            "local_gap_count": local_gap_total,
            "skill_imbalance_count": imbalance_total,
            "avg_progress_p": avg_p_all,
            "avg_theory_m": avg_th_all,
            "avg_code_m": avg_cd_all,
            "avg_effective_m": avg_eff_all,
            "snapshot_count": len(serialized_snapshots),
            "timeline_event_count": len(timeline),
        },
        "topic_map": topic_map,
        "timeline": timeline,
        "snapshots": serialized_snapshots,
        "chart_timeline": chart_timeline,
        "error_distribution": error_distribution,
        "leitner": leitner_info,
    }


# ---------------------------------------------------------------------------
# 2. INSTRUCTOR CLASSROOM ANALYTICS (Dashboard Giảng viên & API)
# ---------------------------------------------------------------------------
def get_instructor_course_analytics(
    db: Session,
    course: Course,
) -> dict[str, Any]:
    """
    Phân tích & Chẩn đoán Lớp học toàn diện cho một khóa học của Giảng viên:
    - Tỷ lệ hoàn thành bài giảng `P(t)` trung bình & tỷ lệ hoàn thành Diagnostic Test của lớp.
    - Biểu đồ cột nhóm (`Grouped Bar`) so sánh trung bình `M_th(t)` vs. `M_code(t)` theo chủ đề (thứ tự Topo).
    - Cảnh báo chủ đề có tỷ lệ `Root Gap` / `Local Gap` cao nhất kèm số lượng sinh viên đang bị chặn.
    - Phân bố 05 nhóm lỗi sai của cả lớp kèm gợi ý chữa bài trước giờ lên lớp.
    - Bảng tổng hợp từng sinh viên trong lớp (`P`, `M_th`, `M_code`, `M`, số `Root Gap`, nhóm lỗi chiếm ưu thế).
    """
    thresholds = load_mastery_thresholds(db)

    all_topics = db.query(Topic).order_by(Topic.course_id.asc(), Topic.order_index.asc(), Topic.id.asc()).all()
    all_topics_map = {t.id: t for t in all_topics}
    course_topics = [t for t in all_topics if t.course_id == course.id]
    course_topic_ids = [t.id for t in course_topics]
    course_topic_set = set(course_topic_ids)

    all_prereq_rows = db.query(TopicPrerequisite).all()
    global_edges = [(r.prerequisite_topic_id, r.topic_id) for r in all_prereq_rows]
    internal_edges = [
        (u, v) for u, v in global_edges if u in course_topic_set and v in course_topic_set
    ]

    ordered_topic_ids = (
        topological_sort(
            nodes=course_topic_ids,
            edges=internal_edges,
            priority_key=lambda tid: (all_topics_map[tid].order_index, tid),
        )
        if course_topic_ids
        else []
    )
    ordered_topics = [all_topics_map[tid] for tid in ordered_topic_ids]

    global_blocking = (
        compute_blocking_factors(nodes=[t.id for t in all_topics], edges=global_edges)
        if all_topics
        else {}
    )
    descendants_by_tid = {
        tid: get_descendants(global_edges, tid) for tid in ordered_topic_ids
    }

    # Xác định tập sinh viên thuộc lớp học (chỉ lấy user có role == 'student')
    enrollments = (
        db.query(CourseEnrollment)
        .filter(CourseEnrollment.course_id == course.id)
        .all()
    )
    enrollment_by_sid = {enr.student_id: enr for enr in enrollments}

    attempt_sids = {
        row[0]
        for row in db.query(AssessmentAttempt.student_id)
        .filter(AssessmentAttempt.course_id == course.id)
        .all()
    }
    diagnostic_attempt_sids = {
        row[0]
        for row in db.query(AssessmentAttempt.student_id)
        .filter(AssessmentAttempt.course_id == course.id, AssessmentAttempt.mode == "diagnostic")
        .all()
    }

    state_sids: set[int] = set()
    progress_sids: set[int] = set()
    if course_topic_ids:
        state_sids = {
            row[0]
            for row in db.query(StudentItemState.student_id)
            .filter(StudentItemState.topic_id.in_(course_topic_ids))
            .all()
        }
        course_lesson_ids = [
            row[0] for row in db.query(Lesson.id).filter(Lesson.topic_id.in_(course_topic_ids)).all()
        ]
        if course_lesson_ids:
            progress_sids = {
                row[0]
                for row in db.query(StudentLessonProgress.student_id)
                .filter(
                    StudentLessonProgress.lesson_id.in_(course_lesson_ids),
                    StudentLessonProgress.is_completed.is_(True),
                )
                .all()
            }

    candidate_sids = set(enrollment_by_sid.keys()) | attempt_sids | state_sids | progress_sids
    class_students: list[User] = []
    if candidate_sids:
        class_students = (
            db.query(User)
            .filter(User.id.in_(candidate_sids), User.role == "student")
            .order_by(User.full_name.asc(), User.id.asc())
            .all()
        )

    student_count = len(class_students)
    student_ids = [s.id for s in class_students]

    # Tải toàn bộ trạng thái câu hỏi / bài tập lỗi của lớp trong khóa học này để phân tích 5 nhóm lỗi
    class_item_states: list[StudentItemState] = []
    if student_ids and course_topic_ids:
        class_item_states = (
            db.query(StudentItemState)
            .filter(
                StudentItemState.student_id.in_(student_ids),
                StudentItemState.topic_id.in_(course_topic_ids),
            )
            .all()
        )

    q_ids = list({st.question_id for st in class_item_states if st.question_id is not None})
    ex_ids = list({st.exercise_id for st in class_item_states if st.exercise_id is not None})
    q_map = {q.id: q for q in db.query(Question).filter(Question.id.in_(q_ids)).all()} if q_ids else {}
    ex_map = {ex.id: ex for ex in db.query(CodingExercise).filter(CodingExercise.id.in_(ex_ids)).all()} if ex_ids else {}

    states_by_student: dict[int, list[StudentItemState]] = {sid: [] for sid in student_ids}
    for st in class_item_states:
        states_by_student.setdefault(st.student_id, []).append(st)

    # Bộ tích lũy thống kê theo từng chủ đề
    topic_acc: dict[int, dict[str, Any]] = {
        tid: {
            "progress_sum": 0.0,
            "theory_sum": 0.0,
            "code_sum": 0.0,
            "effective_sum": 0.0,
            "confidence_sum": 0.0,
            "attempted_count": 0,
            "attempted_theory_sum": 0.0,
            "attempted_code_sum": 0.0,
            "mastered_count": 0,
            "in_progress_count": 0,
            "weak_count": 0,
            "not_started_count": 0,
            "root_gap_count": 0,
            "local_gap_count": 0,
            "skill_imbalance_count": 0,
            "root_source_students": set(),
            "blocked_students": set(),
        }
        for tid in ordered_topic_ids
    }

    class_error_items: dict[str, int] = {e: 0 for e in ERROR_TYPES}
    class_error_occurrences: dict[str, int] = {e: 0 for e in ERROR_TYPES}
    class_error_students: dict[str, set[int]] = {e: set() for e in ERROR_TYPES}

    student_rows: list[dict[str, Any]] = []
    diag_completed_count = 0
    students_with_root_gap = 0
    students_with_any_gap = 0

    for stu in class_students:
        enr = enrollment_by_sid.get(stu.id)
        diag_done = bool((enr and enr.diagnostic_completed) or (stu.id in diagnostic_attempt_sids))
        if diag_done:
            diag_completed_count += 1

        prog = get_course_progress(db, student_id=stu.id, course_id=course.id)
        profile = analyze_student_course_gaps(
            db, student_id=stu.id, course_id=course.id, thresholds=thresholds
        )

        stu_th_vals: list[float] = []
        stu_cd_vals: list[float] = []
        stu_eff_vals: list[float] = []
        stu_root_codes: list[str] = []
        stu_local_codes: list[str] = []
        stu_mastered = 0
        stu_imbalance = 0

        for t_obj in ordered_topics:
            tid = t_obj.id
            t_prof = profile["topics"].get(tid)
            if not t_prof:
                continue
            m_info = t_prof["mastery"]
            g_info = t_prof["gap"]
            acc = topic_acc[tid]

            p_val = float(m_info["progress_p"])
            th_val = float(m_info["theory_m"])
            cd_val = float(m_info["code_m"])
            eff_val = float(m_info["effective_m"])
            c_val = float(m_info["confidence_c"])

            stu_th_vals.append(th_val)
            stu_cd_vals.append(cd_val)
            stu_eff_vals.append(eff_val)

            acc["progress_sum"] += p_val
            acc["theory_sum"] += th_val
            acc["code_sum"] += cd_val
            acc["effective_sum"] += eff_val
            acc["confidence_sum"] += c_val

            if int(m_info.get("total_unique_items", 0) or 0) > 0:
                acc["attempted_count"] += 1
                acc["attempted_theory_sum"] += th_val
                acc["attempted_code_sum"] += cd_val

            status = m_info["mastery_status"]
            if status == "mastered":
                acc["mastered_count"] += 1
                stu_mastered += 1
            elif status == "in_progress":
                acc["in_progress_count"] += 1
            elif status == "weak":
                acc["weak_count"] += 1
            else:
                acc["not_started_count"] += 1

            g_type = g_info["gap_type"]
            if g_type == "root_gap":
                acc["root_gap_count"] += 1
                acc["blocked_students"].add(stu.id)
                stu_root_codes.append(t_obj.code)
                root_src_id = g_info.get("root_gap_topic_id")
                if root_src_id in topic_acc:
                    topic_acc[root_src_id]["root_source_students"].add(stu.id)
                    topic_acc[root_src_id]["blocked_students"].add(stu.id)
            elif g_type == "local_gap":
                acc["local_gap_count"] += 1
                stu_local_codes.append(t_obj.code)
                if descendants_by_tid.get(tid) or g_info.get("is_low_performance"):
                    acc["blocked_students"].add(stu.id)
            elif g_type == "skill_imbalance":
                acc["skill_imbalance_count"] += 1
                stu_imbalance += 1

        # Thống kê lỗi sai của riêng sinh viên này trong khóa học
        stu_err_occ: dict[str, int] = {e: 0 for e in ERROR_TYPES}
        stu_err_items: dict[str, int] = {e: 0 for e in ERROR_TYPES}
        stu_due_leitner = 0
        for st in states_by_student.get(stu.id, []):
            if int(st.fail_count or 0) > 0 or not bool(st.last_is_correct):
                err_key = _resolve_state_error_type(st, q_map, ex_map)
                occ = max(1, int(st.fail_count or 0))
                stu_err_items[err_key] += 1
                stu_err_occ[err_key] += occ
                class_error_items[err_key] += 1
                class_error_occurrences[err_key] += occ
                class_error_students[err_key].add(stu.id)
                if is_leitner_due(st):
                    stu_due_leitner += 1

        stu_dom_err: Optional[str] = None
        if sum(stu_err_items.values()) > 0:
            stu_dom_err = max(ERROR_TYPES, key=lambda e: (stu_err_occ[e], stu_err_items[e]))

        if stu_root_codes:
            students_with_root_gap += 1
        if stu_root_codes or stu_local_codes:
            students_with_any_gap += 1

        n_t = len(ordered_topics)
        stu_avg_th = round(sum(stu_th_vals) / n_t, 2) if n_t else 0.0
        stu_avg_cd = round(sum(stu_cd_vals) / n_t, 2) if n_t else 0.0
        stu_avg_eff = round(sum(stu_eff_vals) / n_t, 2) if n_t else 0.0

        if stu_root_codes:
            risk_level = "high"
            risk_label = "Cần can thiệp (Root Gap)"
            risk_badge = "bg-danger text-white"
        elif stu_local_codes or stu_imbalance > 0:
            risk_level = "medium"
            risk_label = "Cần củng cố"
            risk_badge = "bg-warning text-dark"
        else:
            risk_level = "low"
            risk_label = "Ổn định"
            risk_badge = "bg-success-subtle text-success border border-success-subtle"

        student_rows.append(
            {
                "student_id": stu.id,
                "username": stu.username,
                "full_name": stu.full_name,
                "email": stu.email,
                "is_enrolled": stu.id in enrollment_by_sid,
                "diagnostic_completed": diag_done,
                "progress_p": prog["course_progress_p"],
                "done_lessons": prog["course_done_lessons"],
                "total_lessons": prog["course_total_lessons"],
                "avg_theory_m": stu_avg_th,
                "avg_code_m": stu_avg_cd,
                "avg_effective_m": stu_avg_eff,
                "mastered_topics": stu_mastered,
                "total_topics": n_t,
                "root_gap_count": len(stu_root_codes),
                "root_gap_codes": stu_root_codes,
                "local_gap_count": len(stu_local_codes),
                "local_gap_codes": stu_local_codes,
                "skill_imbalance_count": stu_imbalance,
                "dominant_error_type": stu_dom_err,
                "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(stu_dom_err) if stu_dom_err else None,
                "dominant_error_label": ERROR_TYPE_LABELS.get(stu_dom_err) if stu_dom_err else None,
                "total_error_items": sum(stu_err_items.values()),
                "leitner_due_count": stu_due_leitner,
                "risk_level": risk_level,
                "risk_label": risk_label,
                "risk_badge": risk_badge,
            }
        )

    student_rows.sort(
        key=lambda r: (
            -r["root_gap_count"],
            -r["local_gap_count"],
            r["avg_effective_m"],
            r["full_name"],
        )
    )

    # Xây dựng danh sách thống kê từng chủ đề & cảnh báo Root Gap / Local Gap
    topic_rows: list[dict[str, Any]] = []
    gap_alerts: list[dict[str, Any]] = []

    for topo_rank, t_obj in enumerate(ordered_topics, start=1):
        tid = t_obj.id
        acc = topic_acc[tid]
        denom = student_count if student_count > 0 else 0
        att_cnt = acc["attempted_count"]

        avg_p = round(acc["progress_sum"] / denom, 2) if denom else 0.0
        avg_th = round(acc["theory_sum"] / denom, 2) if denom else 0.0
        avg_cd = round(acc["code_sum"] / denom, 2) if denom else 0.0
        avg_eff = round(acc["effective_sum"] / denom, 2) if denom else 0.0
        avg_c = round(acc["confidence_sum"] / denom, 4) if denom else 0.0

        avg_th_att = round(acc["attempted_theory_sum"] / att_cnt, 2) if att_cnt else 0.0
        avg_cd_att = round(acc["attempted_code_sum"] / att_cnt, 2) if att_cnt else 0.0

        rg_cnt = acc["root_gap_count"]
        lg_cnt = acc["local_gap_count"]
        imb_cnt = acc["skill_imbalance_count"]
        comb_cnt = rg_cnt + lg_cnt
        src_cnt = len(acc["root_source_students"])
        blocked_cnt = len(acc["blocked_students"])

        rg_rate = round((rg_cnt / denom) * 100.0, 2) if denom else 0.0
        lg_rate = round((lg_cnt / denom) * 100.0, 2) if denom else 0.0
        imb_rate = round((imb_cnt / denom) * 100.0, 2) if denom else 0.0
        comb_rate = round((comb_cnt / denom) * 100.0, 2) if denom else 0.0
        b_factor = global_blocking.get(tid, 0.0)
        desc_cnt = len(descendants_by_tid.get(tid, set()))

        row = {
            "topic_id": tid,
            "topic_code": t_obj.code,
            "topic_title": t_obj.title,
            "topo_rank": topo_rank,
            "blocking_factor": b_factor,
            "descendant_count": desc_cnt,
            "student_count": student_count,
            "attempted_student_count": att_cnt,
            "avg_progress_p": avg_p,
            "avg_theory_m": avg_th,
            "avg_code_m": avg_cd,
            "avg_effective_m": avg_eff,
            "avg_confidence_c": avg_c,
            "avg_theory_m_attempted": avg_th_att,
            "avg_code_m_attempted": avg_cd_att,
            "mastered_count": acc["mastered_count"],
            "in_progress_count": acc["in_progress_count"],
            "weak_count": acc["weak_count"],
            "not_started_count": acc["not_started_count"],
            "root_gap_count": rg_cnt,
            "root_gap_rate": rg_rate,
            "local_gap_count": lg_cnt,
            "local_gap_rate": lg_rate,
            "skill_imbalance_count": imb_cnt,
            "skill_imbalance_rate": imb_rate,
            "combined_gap_count": comb_cnt,
            "combined_gap_rate": comb_rate,
            "root_source_student_count": src_cnt,
            "blocked_student_count": blocked_cnt,
        }
        topic_rows.append(row)

        if rg_cnt > 0 or lg_cnt > 0 or src_cnt > 0:
            if rg_cnt > 0:
                alert_type = "root_gap"
                alert_badge = "bg-danger text-white"
                rec_vi = (
                    f"{rg_cnt}/{student_count} sinh viên ({rg_rate}%) gặp Root Gap tại {t_obj.code} – {t_obj.title} "
                    f"(hiện có {blocked_cnt} sinh viên đang bị chặn trên lộ trình). "
                    "Giảng viên nên hệ thống hóa lại kiến thức tiên quyết gốc trước khi giảng sâu chủ đề này."
                )
            elif src_cnt > 0:
                alert_type = "root_gap_source"
                alert_badge = "bg-danger text-white"
                rec_vi = (
                    f"Chủ đề nền tảng {t_obj.code} – {t_obj.title} (B = {b_factor}) đang là nguồn gốc gây Root Gap "
                    f"làm chặn {blocked_cnt} sinh viên ở các chủ đề kế tiếp ({lg_rate}% Local Gap trực tiếp)."
                )
            else:
                alert_type = "local_gap"
                alert_badge = "bg-warning text-dark"
                rec_vi = (
                    f"{lg_cnt}/{student_count} sinh viên ({lg_rate}%) gặp Local Gap cục bộ tại {t_obj.code} – {t_obj.title} "
                    f"({blocked_cnt} sinh viên đang vướng lỗ hổng). Cần tăng cường chữa bài tập thực hành tại chủ đề này."
                )

            gap_alerts.append(
                {
                    **row,
                    "alert_type": alert_type,
                    "alert_badge": alert_badge,
                    "recommendation_vi": rec_vi,
                }
            )

    gap_alerts.sort(
        key=lambda a: (
            -a["root_gap_rate"],
            -a["root_source_student_count"],
            -a["combined_gap_rate"],
            -a["blocked_student_count"],
            -a["blocking_factor"],
            a["topo_rank"],
        )
    )

    highest_root_gap = next(
        (a for a in gap_alerts if a["root_gap_count"] > 0 or a["root_source_student_count"] > 0),
        None,
    )
    highest_gap = gap_alerts[0] if gap_alerts else None

    # Phân bố 5 nhóm lỗi sai của cả lớp
    total_class_err_items = sum(class_error_items.values())
    total_class_err_occ = sum(class_error_occurrences.values())
    err_percentages = {
        e: round((class_error_occurrences[e] / total_class_err_occ) * 100.0, 1) if total_class_err_occ > 0 else 0.0
        for e in ERROR_TYPES
    }
    class_dom_err: Optional[str] = None
    if total_class_err_occ > 0:
        class_dom_err = max(
            ERROR_TYPES,
            key=lambda e: (class_error_occurrences[e], len(class_error_students[e]), class_error_items[e]),
        )

    teaching_advice = (
        INSTRUCTOR_ERROR_TEACHING_ADVICE[class_dom_err]
        if class_dom_err
        else "Lớp học hiện chưa ghi nhận nhóm lỗi sai nổi bật."
    )

    error_distribution = {
        "keys": list(ERROR_TYPES),
        "labels": [ERROR_TYPE_SHORT_LABELS[e] for e in ERROR_TYPES],
        "full_labels": [ERROR_TYPE_LABELS[e] for e in ERROR_TYPES],
        "item_counts": class_error_items,
        "occurrences": class_error_occurrences,
        "affected_students": {e: len(class_error_students[e]) for e in ERROR_TYPES},
        "percentages": err_percentages,
        "values": [class_error_occurrences[e] for e in ERROR_TYPES],
        "item_values": [class_error_items[e] for e in ERROR_TYPES],
        "total_error_items": total_class_err_items,
        "total_occurrences": total_class_err_occ,
        "dominant_error_type": class_dom_err,
        "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(class_dom_err) if class_dom_err else None,
        "dominant_error_label": ERROR_TYPE_LABELS.get(class_dom_err) if class_dom_err else None,
        "teaching_advice_vi": teaching_advice,
    }

    grouped_bar_chart = {
        "labels": [f"{r['topic_code']} – {r['topic_title']}" for r in topic_rows],
        "short_labels": [r["topic_code"] for r in topic_rows],
        "avg_theory_m": [r["avg_theory_m"] for r in topic_rows],
        "avg_code_m": [r["avg_code_m"] for r in topic_rows],
        "avg_effective_m": [r["avg_effective_m"] for r in topic_rows],
        "avg_progress_p": [r["avg_progress_p"] for r in topic_rows],
        "root_gap_rates": [r["root_gap_rate"] for r in topic_rows],
        "local_gap_rates": [r["local_gap_rate"] for r in topic_rows],
    }

    avg_class_p = (
        round(sum(s["progress_p"] for s in student_rows) / student_count, 2) if student_count else 0.0
    )
    diag_rate = (
        round((diag_completed_count / student_count) * 100.0, 2) if student_count else 0.0
    )
    avg_class_th = (
        round(sum(s["avg_theory_m"] for s in student_rows) / student_count, 2) if student_count else 0.0
    )
    avg_class_cd = (
        round(sum(s["avg_code_m"] for s in student_rows) / student_count, 2) if student_count else 0.0
    )
    avg_class_eff = (
        round(sum(s["avg_effective_m"] for s in student_rows) / student_count, 2) if student_count else 0.0
    )

    return {
        "course": {
            "course_id": course.id,
            "code": course.code,
            "title": course.title,
            "instructor_id": course.instructor_id,
            "is_published": course.is_published,
            "topic_count": len(ordered_topics),
        },
        "thresholds": thresholds,
        "overview": {
            "student_count": student_count,
            "enrolled_count": sum(1 for s in student_rows if s["is_enrolled"]),
            "avg_progress_p": avg_class_p,
            "diagnostic_completed_count": diag_completed_count,
            "diagnostic_completion_rate": diag_rate,
            "avg_theory_m": avg_class_th,
            "avg_code_m": avg_class_cd,
            "avg_effective_m": avg_class_eff,
            "students_with_root_gap_count": students_with_root_gap,
            "students_with_any_gap_count": students_with_any_gap,
            "total_error_items": total_class_err_items,
            "total_error_occurrences": total_class_err_occ,
            "dominant_error_type": class_dom_err,
            "dominant_error_short": ERROR_TYPE_SHORT_LABELS.get(class_dom_err) if class_dom_err else None,
            "dominant_error_label": ERROR_TYPE_LABELS.get(class_dom_err) if class_dom_err else None,
            "teaching_advice_vi": teaching_advice,
        },
        "topics": topic_rows,
        "grouped_bar_chart": grouped_bar_chart,
        "gap_alerts": gap_alerts,
        "highest_root_gap_topic": highest_root_gap,
        "highest_gap_topic": highest_gap,
        "error_distribution": error_distribution,
        "students": student_rows,
    }
