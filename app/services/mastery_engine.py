"""
Mô-đun Tính toán Năng lực Kép M_th(t), M_code(t), Độ tin cậy C(t), Sàn kép & Lịch sử Snapshot (Chặng 4).

Bám sát Mục 7.1 Đề xuất Đề tài SmartLearn:
1. Tiến độ đọc bài giảng (độc lập hoàn toàn với năng lực):
       P(t) = (L_done(t) / L_total(t)) * 100
2. Độ tin cậy đánh giá C(t) thuộc [0, 1]:
       C(t) = 0.5 * min(1, U_th(t) / N_min,th) + 0.5 * min(1, U_code(t) / N_min,code)
3. Bằng chứng hiệu dụng chống học vẹt câu cũ e_q (từ `student_item_states`):
       e_q = 0                                   nếu c_{q,last} = 0
       e_q = 1.0                                 nếu c_{q,last} = 1 và f_q = 0
       e_q = max(0.50, 1 / (1 + 0.35 * f_q))     nếu c_{q,last} = 1 và f_q >= 1
   và bằng chứng thực hành gõ code e_p = r_p * eta_p.
4. Điểm năng lực hai trục & Điểm thành thạo hiệu lực:
       M_th(t)   = (sum_{q in Q_th(t)} w_q * e_q / sum_{q in Q_th(t)} w_q) * 100
       M_code(t) = (sum_{p in P_code(t)} w_p * e_p / sum_{p in P_code(t)} w_p) * 100
       M_raw(t)  = w_th * M_th(t) + w_code * M_code(t)
       M(t)      = M_raw(t) * C(t)
5. Điều kiện công nhận Thành thạo (Mastered – Sàn kép):
       C(t) >= confidence_threshold (0.75)
   AND M(t) >= mastery_threshold    (75.0)
   AND M_th(t) >= theory_floor      (60.0)
   AND M_code(t) >= code_floor      (65.0)
"""

from __future__ import annotations

from typing import Any, Iterable, Optional

from sqlalchemy.orm import Session

from app.models import (
    CodingExercise,
    ERROR_TYPES,
    Lesson,
    Question,
    StudentItemState,
    StudentLessonProgress,
    SystemSetting,
    Topic,
)
from app.services.progress_service import calculate_progress_percent

DEFAULT_MASTERY_THRESHOLDS: dict[str, float] = {
    "theory_weight": 0.40,
    "code_weight": 0.60,
    "mastery_threshold": 75.0,
    "theory_floor": 60.0,
    "code_floor": 65.0,
    "confidence_threshold": 0.75,
    "min_theory_questions": 3.0,
    "min_code_exercises": 5.0,
}

SKILL_IMBALANCE_DELTA: float = 25.0

MASTERY_STATUS_LABELS: dict[str, str] = {
    "not_started": "Chưa kiểm tra",
    "weak": "Cần củng cố",
    "in_progress": "Đang tiến bộ",
    "mastered": "Thành thạo",
}

MASTERY_STATUS_BADGES: dict[str, str] = {
    "not_started": "bg-secondary-subtle text-secondary border border-secondary-subtle",
    "weak": "bg-danger-subtle text-danger border border-danger-subtle",
    "in_progress": "bg-warning-subtle text-warning-emphasis border border-warning-subtle",
    "mastered": "bg-success-subtle text-success border border-success-subtle",
}


def load_mastery_thresholds(db: Session) -> dict[str, float]:
    """Đọc bộ tham số ngưỡng hệ thống từ bảng `system_settings` (kèm giá trị mặc định an toàn)."""
    thresholds = dict(DEFAULT_MASTERY_THRESHOLDS)
    rows = (
        db.query(SystemSetting)
        .filter(SystemSetting.setting_key.in_(tuple(DEFAULT_MASTERY_THRESHOLDS.keys())))
        .all()
    )
    for row in rows:
        try:
            val = float(str(row.setting_value).strip())
        except (TypeError, ValueError):
            continue
        if row.setting_key in ("min_theory_questions", "min_code_exercises"):
            thresholds[row.setting_key] = max(1.0, val)
        elif row.setting_key in ("theory_weight", "code_weight", "confidence_threshold"):
            thresholds[row.setting_key] = max(0.0, min(1.0, val))
        else:
            thresholds[row.setting_key] = max(0.0, min(100.0, val))

    weight_sum = thresholds["theory_weight"] + thresholds["code_weight"]
    if weight_sum <= 0:
        thresholds["theory_weight"] = DEFAULT_MASTERY_THRESHOLDS["theory_weight"]
        thresholds["code_weight"] = DEFAULT_MASTERY_THRESHOLDS["code_weight"]
    elif abs(weight_sum - 1.0) > 1e-6:
        thresholds["theory_weight"] = round(thresholds["theory_weight"] / weight_sum, 4)
        thresholds["code_weight"] = round(1.0 - thresholds["theory_weight"], 4)

    return thresholds


def compute_confidence(
    unique_theory_count: int,
    unique_code_count: int,
    min_theory_questions: int | float = 3,
    min_code_exercises: int | float = 5,
) -> tuple[float, float, float]:
    """
    Tính độ tin cậy đánh giá theo Mục 7.1(2):
        C_th   = min(1, U_th / N_min,th)
        C_code = min(1, U_code / N_min,code)
        C(t)   = 0.5 * C_th + 0.5 * C_code
    Trả về bộ 3 `(confidence_c, confidence_th, confidence_code)`.
    """
    n_th = max(1.0, float(min_theory_questions))
    n_code = max(1.0, float(min_code_exercises))
    u_th = max(0, int(unique_theory_count))
    u_code = max(0, int(unique_code_count))

    c_th = min(1.0, u_th / n_th)
    c_code = min(1.0, u_code / n_code)
    c_total = 0.5 * c_th + 0.5 * c_code
    return round(c_total, 4), round(c_th, 4), round(c_code, 4)


def compute_weighted_dimension_score(items: Iterable[tuple[int | float, float]]) -> float:
    """
    Tính điểm thành phần có trọng số độ khó w_i in {1, 2, 3} và bằng chứng hiệu dụng e_i in [0, 1]:
        M_dim = (sum(w_i * e_i) / sum(w_i)) * 100
    Nếu tập rỗng, trả về 0.0.
    """
    total_w = 0.0
    weighted_e = 0.0
    for weight, evidence in items:
        w = max(1.0, float(weight or 1.0))
        e = max(0.0, min(1.0, float(evidence or 0.0)))
        total_w += w
        weighted_e += w * e
    if total_w <= 0.0:
        return 0.0
    return round((weighted_e / total_w) * 100.0, 2)


def determine_dominant_error_type(
    error_records: Optional[Iterable[dict[str, Any]]],
    mastery_status: str = "in_progress",
) -> Optional[str]:
    """
    Xác định nhóm lỗi sai chiếm ưu thế tau*(s, t) từ trạng thái các câu hỏi / bài tập code của chủ đề:
    - Ưu tiên các mục đang sai ở lần gần nhất (`last_is_correct == False`), có trọng số theo `difficulty_weight * max(1, fail_count)`.
    - Nếu tất cả các mục hiện tại đã sửa đúng nhưng chủ đề CHƯA đạt `mastered` (ví dụ bị trần học vẹt e_q <= 0.7407),
      truy xuất nhóm lỗi lịch sử (`fail_count > 0`) để phục vụ gợi ý ôn tập / Re-assessment.
    """
    if not error_records:
        return None

    active_scores: dict[str, float] = {err: 0.0 for err in ERROR_TYPES}
    historical_scores: dict[str, float] = {err: 0.0 for err in ERROR_TYPES}

    for rec in error_records:
        err = rec.get("error_type")
        if err not in ERROR_TYPES:
            continue
        weight = max(1.0, float(rec.get("weight", 1) or 1))
        fails = max(0, int(rec.get("fail_count", 0) or 0))
        is_correct = bool(rec.get("last_is_correct", False))

        if not is_correct:
            active_scores[err] += weight * max(1, fails)
        elif fails > 0:
            historical_scores[err] += weight * fails

    best_active = max(active_scores.items(), key=lambda kv: kv[1])
    if best_active[1] > 0:
        return best_active[0]

    if mastery_status != "mastered":
        best_hist = max(historical_scores.items(), key=lambda kv: kv[1])
        if best_hist[1] > 0:
            return best_hist[0]

    return None


def compute_topic_mastery_from_items(
    theory_items: Iterable[tuple[int | float, float]],
    code_items: Iterable[tuple[int | float, float]],
    progress_p: float = 0.0,
    thresholds: Optional[dict[str, float]] = None,
    error_records: Optional[Iterable[dict[str, Any]]] = None,
    discounted_correct_count: int = 0,
) -> dict[str, Any]:
    """
    Hàm thuần toán học (pure function) tính toàn bộ hồ sơ năng lực kép cho 1 chủ đề t.
    Dễ dàng kiểm thử đơn vị độc lập với mọi biên toán học.

    Tham số:
    - `theory_items`: Danh sách các cặp `(w_q, e_q)` của câu hỏi độc nhất nhóm Lý thuyết (`skill_dimension='theory'`).
    - `code_items`: Danh sách các cặp `(w_p, e_p)` của câu hỏi độc nhất nhóm Code (`skill_dimension='code'`)
      VÀ bài tập Thực hành Gõ Code (`coding_exercises`).
    - `progress_p`: Tiến độ đọc bài giảng P(t) (hoàn toàn tách rời, không ảnh hưởng tới M_th, M_code, C, M).
    - `thresholds`: Bộ ngưỡng hệ thống (mặc định dùng `DEFAULT_MASTERY_THRESHOLDS`).
    """
    cfg = dict(DEFAULT_MASTERY_THRESHOLDS)
    if thresholds:
        cfg.update(thresholds)

    th_list = [(max(1.0, float(w or 1.0)), max(0.0, min(1.0, float(e or 0.0)))) for w, e in theory_items]
    cd_list = [(max(1.0, float(w or 1.0)), max(0.0, min(1.0, float(e or 0.0)))) for w, e in code_items]

    u_th = len(th_list)
    u_code = len(cd_list)
    total_unique = u_th + u_code

    theory_m = compute_weighted_dimension_score(th_list)
    code_m = compute_weighted_dimension_score(cd_list)
    observed_m = compute_weighted_dimension_score(th_list + cd_list)

    confidence_c, confidence_th, confidence_code = compute_confidence(
        unique_theory_count=u_th,
        unique_code_count=u_code,
        min_theory_questions=cfg["min_theory_questions"],
        min_code_exercises=cfg["min_code_exercises"],
    )

    raw_m = round(cfg["theory_weight"] * theory_m + cfg["code_weight"] * code_m, 2)
    effective_m = round(raw_m * confidence_c, 2)

    meets_confidence = confidence_c >= cfg["confidence_threshold"]
    meets_mastery = effective_m >= cfg["mastery_threshold"]
    meets_theory_floor = (u_th > 0) and (theory_m >= cfg["theory_floor"])
    meets_code_floor = (u_code > 0) and (code_m >= cfg["code_floor"])

    # Phân loại trạng thái thành thạo 4 mức: not_started / weak / in_progress / mastered
    if total_unique == 0:
        mastery_status = "not_started"
    elif meets_confidence and meets_mastery and meets_theory_floor and meets_code_floor:
        mastery_status = "mastered"
    elif confidence_c < 0.50:
        mastery_status = "weak" if observed_m < 50.0 else "in_progress"
    else:
        mastery_status = "weak" if (effective_m < 45.0 or raw_m < 45.0) else "in_progress"

    # Phát hiện lệch kỹ năng giữa Lý thuyết và Thực hành Code
    has_skill_imbalance = False
    imbalance_direction: Optional[str] = None
    if total_unique > 0 and mastery_status != "mastered":
        if u_th > 0 and u_code > 0:
            diff = theory_m - code_m
            if meets_theory_floor and not meets_code_floor and (diff >= 15.0 or effective_m >= cfg["mastery_threshold"]):
                has_skill_imbalance = True
                imbalance_direction = "theory_strong_code_weak"
            elif meets_code_floor and not meets_theory_floor and (-diff >= 15.0 or effective_m >= cfg["mastery_threshold"]):
                has_skill_imbalance = True
                imbalance_direction = "code_strong_theory_weak"
            elif abs(diff) >= SKILL_IMBALANCE_DELTA:
                has_skill_imbalance = True
                imbalance_direction = "theory_strong_code_weak" if diff > 0 else "code_strong_theory_weak"
        elif u_th >= int(cfg["min_theory_questions"]) and u_code == 0 and theory_m >= cfg["theory_floor"]:
            has_skill_imbalance = True
            imbalance_direction = "theory_strong_code_weak"
        elif u_code >= int(cfg["min_code_exercises"]) and u_th == 0 and code_m >= cfg["code_floor"]:
            has_skill_imbalance = True
            imbalance_direction = "code_strong_theory_weak"

    # Phát hiện trường hợp chạm trần câu cũ (đã đủ độ tin cậy, tất cả câu hiện tại đều đúng hoặc bị chiết khấu e_q < 1,
    # điểm gần đạt nhưng bị chặn dưới ngưỡng Mastered do chiết khấu chống học vẹt)
    is_rote_capped = bool(
        discounted_correct_count > 0
        and meets_confidence
        and mastery_status != "mastered"
        and effective_m < cfg["mastery_threshold"]
        and raw_m >= 50.0
    )

    dominant_error_type = determine_dominant_error_type(error_records, mastery_status=mastery_status)

    return {
        "progress_p": round(max(0.0, min(100.0, float(progress_p))), 2),
        "unique_theory_count": u_th,
        "unique_code_count": u_code,
        "total_unique_items": total_unique,
        "theory_m": theory_m,
        "code_m": code_m,
        "observed_m": observed_m,
        "confidence_th": confidence_th,
        "confidence_code": confidence_code,
        "confidence_c": confidence_c,
        "raw_m": raw_m,
        "effective_m": effective_m,
        "mastery_status": mastery_status,
        "mastery_status_label": MASTERY_STATUS_LABELS[mastery_status],
        "mastery_status_badge": MASTERY_STATUS_BADGES[mastery_status],
        "meets_confidence": meets_confidence,
        "meets_mastery": meets_mastery,
        "meets_theory_floor": meets_theory_floor,
        "meets_code_floor": meets_code_floor,
        "has_skill_imbalance": has_skill_imbalance,
        "imbalance_direction": imbalance_direction,
        "is_rote_capped": is_rote_capped,
        "discounted_correct_count": discounted_correct_count,
        "dominant_error_type": dominant_error_type,
    }


def compute_student_topics_mastery_bulk(
    db: Session,
    student_id: int,
    topic_ids: Iterable[int],
    thresholds: Optional[dict[str, float]] = None,
) -> dict[int, dict[str, Any]]:
    """
    Tính toán đồng loạt hồ sơ năng lực kép cho danh sách `topic_ids` của một sinh viên
    chỉ bằng truy vấn gộp (tránh triệt để N+1 queries).
    """
    tid_list = list(dict.fromkeys(int(tid) for tid in topic_ids))
    if not tid_list:
        return {}

    cfg = thresholds if thresholds is not None else load_mastery_thresholds(db)

    # 1. Tính tiến độ đọc bài giảng P(t) độc lập cho từng chủ đề
    lessons = db.query(Lesson.id, Lesson.topic_id).filter(Lesson.topic_id.in_(tid_list)).all()
    all_lesson_ids = [lid for lid, _ in lessons]
    completed_lesson_ids: set[int] = set()
    if all_lesson_ids and student_id:
        completed_lesson_ids = {
            row[0]
            for row in db.query(StudentLessonProgress.lesson_id)
            .filter(
                StudentLessonProgress.student_id == student_id,
                StudentLessonProgress.lesson_id.in_(all_lesson_ids),
                StudentLessonProgress.is_completed.is_(True),
            )
            .all()
        }

    lessons_by_topic: dict[int, list[int]] = {tid: [] for tid in tid_list}
    for lid, tid in lessons:
        lessons_by_topic[tid].append(lid)

    progress_by_topic: dict[int, float] = {}
    for tid in tid_list:
        t_lessons = lessons_by_topic[tid]
        done_cnt = sum(1 for lid in t_lessons if lid in completed_lesson_ids)
        progress_by_topic[tid] = calculate_progress_percent(done_cnt, len(t_lessons))

    # 2. Tải toàn bộ trạng thái bằng chứng độc nhất `student_item_states` kèm trọng số độ khó
    states = (
        db.query(StudentItemState)
        .filter(
            StudentItemState.student_id == student_id,
            StudentItemState.topic_id.in_(tid_list),
        )
        .all()
    )

    q_ids = [st.question_id for st in states if st.question_id is not None]
    ex_ids = [st.exercise_id for st in states if st.exercise_id is not None]

    questions_map: dict[int, Question] = {}
    if q_ids:
        questions_map = {
            q.id: q
            for q in db.query(Question).filter(Question.id.in_(q_ids)).all()
        }

    exercises_map: dict[int, CodingExercise] = {}
    if ex_ids:
        exercises_map = {
            ex.id: ex
            for ex in db.query(CodingExercise).filter(CodingExercise.id.in_(ex_ids)).all()
        }

    theory_items_by_topic: dict[int, list[tuple[int, float]]] = {tid: [] for tid in tid_list}
    code_items_by_topic: dict[int, list[tuple[int, float]]] = {tid: [] for tid in tid_list}
    errors_by_topic: dict[int, list[dict[str, Any]]] = {tid: [] for tid in tid_list}
    discounted_by_topic: dict[int, int] = {tid: 0 for tid in tid_list}

    for st in states:
        tid = st.topic_id
        if tid not in theory_items_by_topic:
            continue

        if st.item_type == "question" and st.question_id is not None:
            q = questions_map.get(st.question_id)
            if q is None:
                continue
            weight = max(1, int(q.difficulty_weight or 1))
            evidence = float(st.effective_evidence or 0.0)
            if q.skill_dimension == "code":
                code_items_by_topic[tid].append((weight, evidence))
            else:
                theory_items_by_topic[tid].append((weight, evidence))

            if st.last_is_correct and (st.fail_count or 0) > 0 and evidence < 1.0:
                discounted_by_topic[tid] += 1

            err_type = st.last_error_type or (None if st.last_is_correct else q.primary_error_type)
            errors_by_topic[tid].append(
                {
                    "error_type": err_type,
                    "weight": weight,
                    "fail_count": st.fail_count or 0,
                    "last_is_correct": bool(st.last_is_correct),
                }
            )
        elif st.item_type == "coding_exercise" and st.exercise_id is not None:
            ex = exercises_map.get(st.exercise_id)
            if ex is None:
                continue
            weight = max(1, int(ex.difficulty_weight or 2))
            evidence = float(st.effective_evidence or 0.0)
            code_items_by_topic[tid].append((weight, evidence))

            if st.last_is_correct and (st.fail_count or 0) > 3 and evidence < 1.0:
                discounted_by_topic[tid] += 1

            err_type = st.last_error_type or (None if st.last_is_correct else ex.primary_error_type)
            errors_by_topic[tid].append(
                {
                    "error_type": err_type,
                    "weight": weight,
                    "fail_count": st.fail_count or 0,
                    "last_is_correct": bool(st.last_is_correct),
                }
            )

    results: dict[int, dict[str, Any]] = {}
    for tid in tid_list:
        metrics = compute_topic_mastery_from_items(
            theory_items=theory_items_by_topic[tid],
            code_items=code_items_by_topic[tid],
            progress_p=progress_by_topic[tid],
            thresholds=cfg,
            error_records=errors_by_topic[tid],
            discounted_correct_count=discounted_by_topic[tid],
        )
        metrics["topic_id"] = tid
        results[tid] = metrics

    return results


def compute_student_topic_mastery(
    db: Session,
    student_id: int,
    topic_id: int,
    thresholds: Optional[dict[str, float]] = None,
) -> dict[str, Any]:
    """Tính hồ sơ năng lực kép cho 1 chủ đề đơn lẻ của sinh viên."""
    topic = db.get(Topic, topic_id)
    if topic is None:
        raise ValueError(f"Không tìm thấy chủ đề id={topic_id}.")
    bulk = compute_student_topics_mastery_bulk(db, student_id=student_id, topic_ids=[topic_id], thresholds=thresholds)
    return bulk[topic_id]
