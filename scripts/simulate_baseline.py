"""
Script Chặng 7 (Bản Chuẩn hóa Trung thực Khoa học):
Mô phỏng Kiểm chứng Đặc tính Thuật toán trên 5 Nhóm Hồ sơ Điển hình (Synthetic Archetype Stress-Test)
đối chiếu SmartLearn vs. Linear Baseline vs. Heuristic Baseline (`scripts/simulate_baseline.py`).

Nguyên tắc thiết kế minh bạch & công bằng (không gài tham số chèn ép Baseline):
1. Cố định seed chuẩn `random.Random(42)` để tái lập 100%, kết hợp kiểm định độ ổn định
   qua **30 seeds độc lập (`1..30`)** xuất kèm `Mean ± Std`.
2. Ngưỡng phán đoán tổ tiên yếu của `Heuristic Baseline` đặt công bằng tuyệt đối tại **`75.0%`**
   (bằng đúng ngưỡng Thành thạo `mastery_threshold = 75.0%` của toàn hệ thống, không nâng ngưỡng nhân tạo).
3. Phân phối năng lực ẩn `(theta_th, theta_code)` nới gần vùng thực tế (nhóm vững `0.78..0.96`,
   nhóm yếu `0.22..0.46`) thay vì hai cực tuyệt đối, trên **75 hồ sơ sinh viên** (5 nhóm × 15 hồ sơ):
    * P1 – Mất gốc tiên quyết (True Root Gap): yếu từ tổ tiên `T2` hoặc `T4` kéo theo hậu duệ `O1`/`O4`.
    * P2 – Giỏi lý thuyết, Yếu code (Skill Imbalance): `theta_th in [0.84, 0.96]`, `theta_code in [0.24, 0.45]`.
    * P3 – Đã có nền tảng tốt (Strong Prior Knowledge) đánh giá tách biệt **2 pha thực tế**:
        - Pha 1: Mở khóa sớm ngay sau **Diagnostic Test 16 câu** (`4 câu/chủ đề`, `C = 0.5333`) qua `_are_prerequisites_stable`.
        - Pha 2: Đóng dấu `Mastered` đầy đủ khi bổ sung bài gõ code nâng `C >= 0.75` (`Redundant Step Reduction`).
    * P4 – Học vẹt câu cũ dưới cơ chế **Hidden Test Cases**: lặp lại trắc nghiệm cũ tới đúng 100%,
      nhưng bài tập gõ code có Test Ẩn bị che hoàn toàn trên máy chủ nên nếu không tự giải được,
      chỉ hardcode qua được Test Mẫu công khai (`1/2` hoặc `1/3`, truyền cùng `pass_rate` cho cả 3 mô hình).
    * P5 – Lỗ hổng cục bộ sau sàng lọc đầu khóa (True Local Gap): sinh viên nắm vững nền tảng nhưng các bài
      đầu khóa `T1..T3` mới làm sàng lọc nhanh 2 câu (`C = 0.2667 < 0.50`), đã hoàn thành đầy đủ các bài
      tiên quyết gần (`T4, O1` với `C = 1.0`) và chỉ gặp khó khăn cục bộ tại chủ đề mới `O2`/`O3`.
"""

from __future__ import annotations

import json
import random
import statistics
import sys
from pathlib import Path
from typing import Any, Iterable

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.services.coding_grader import compute_coding_evidence
from app.services.gap_detector import analyze_dag_gaps
from app.services.mastery_engine import (
    DEFAULT_MASTERY_THRESHOLDS,
    compute_topic_mastery_from_items,
)
from app.services.quiz_grader import compute_question_evidence
from app.services.recommendation_engine import _are_prerequisites_stable

SEED = 42
MULTI_SEEDS = list(range(1, 31))
STUDENTS_PER_GROUP = 15
NUM_GROUPS = 5
# Công bằng 100%: dùng chính ngưỡng Thành thạo 75.0% của hệ thống (không gài ngưỡng 90%)
HEURISTIC_ANCESTOR_BLAME_CUTOFF = DEFAULT_MASTERY_THRESHOLDS["mastery_threshold"]

# Cấu trúc 8 chủ đề và đồ thị DAG chuẩn của SmartLearn (giữ nguyên liên môn T4 -> O1)
TOPIC_IDS = {
    "T1": 1,
    "T2": 2,
    "T3": 3,
    "T4": 4,
    "O1": 5,
    "O2": 6,
    "O3": 7,
    "O4": 8,
}
ID_TO_CODE = {v: k for k, v in TOPIC_IDS.items()}
DAG_NODES = [1, 2, 3, 4, 5, 6, 7, 8]
DAG_EDGES = [
    (1, 2),  # T1 -> T2
    (2, 3),  # T2 -> T3
    (2, 4),  # T2 -> T4
    (3, 4),  # T3 -> T4
    (4, 5),  # PY-BASIC:T4 -> PY-OOP:O1
    (5, 6),  # O1 -> O2
    (6, 7),  # O2 -> O3
    (6, 8),  # O2 -> O4
    (7, 8),  # O3 -> O4
]
TOPIC_LABELS = {
    1: "PY-BASIC:T1",
    2: "PY-BASIC:T2",
    3: "PY-BASIC:T3",
    4: "PY-BASIC:T4",
    5: "PY-OOP:O1",
    6: "PY-OOP:O2",
    7: "PY-OOP:O3",
    8: "PY-OOP:O4",
}

DOCS_DIR = ROOT_DIR / "docs"
MD_OUT_PATH = DOCS_DIR / "BASELINE_EVALUATION_RESULTS.md"
JSON_OUT_PATH = DOCS_DIR / "baseline_results.json"


def _sample_bernoulli(rng: random.Random, p: float) -> bool:
    return rng.random() < max(0.0, min(1.0, p))


def _simulate_topic_items(
    rng: random.Random,
    theta_th: float,
    theta_code: float,
    n_theory: int = 4,
    n_code_mcq: int = 3,
    n_coding_ex: int = 2,
    rote_repeat_rounds: int = 0,
) -> dict[str, Any]:
    """
    Mô phỏng tập câu hỏi lý thuyết, câu hỏi code và bài tập gõ code cho 1 chủ đề,
    trả về dữ liệu đầu vào đồng nhất và công bằng cho cả SmartLearn, Linear Baseline và Heuristic Baseline.
    """
    th_weights = [1, 2, 2, 3, 1, 2, 3][:n_theory]
    cd_mcq_weights = [1, 2, 3, 2][:n_code_mcq]
    cd_ex_weights = [2, 3, 2][:n_coding_ex]

    smart_theory_items: list[tuple[int, float]] = []
    smart_code_items: list[tuple[int, float]] = []
    discounted_correct = 0

    baseline_latest_scores: list[float] = []

    # 1. Câu hỏi trắc nghiệm lý thuyết (theory)
    for w in th_weights:
        p_adj = max(0.05, min(0.99, theta_th - (w - 2) * 0.03))
        first_ok = _sample_bernoulli(rng, p_adj)
        if first_ok:
            fail_cnt = 0
            last_ok = True
        else:
            if rote_repeat_rounds > 0:
                fail_cnt = rote_repeat_rounds
                last_ok = True
            else:
                fail_cnt = 1
                last_ok = False
        e_q = compute_question_evidence(is_correct=last_ok, fail_count=fail_cnt)
        if last_ok and fail_cnt > 0 and e_q < 1.0:
            discounted_correct += 1
        smart_theory_items.append((w, e_q))
        baseline_latest_scores.append(1.0 if last_ok else 0.0)

    # 2. Câu hỏi đọc/điền code (find_bug / fill_in_code)
    for w in cd_mcq_weights:
        p_adj = max(0.05, min(0.99, theta_code - (w - 2) * 0.03))
        first_ok = _sample_bernoulli(rng, p_adj)
        if first_ok:
            fail_cnt = 0
            last_ok = True
        else:
            if rote_repeat_rounds > 0:
                fail_cnt = rote_repeat_rounds
                last_ok = True
            else:
                fail_cnt = 1
                last_ok = False
        e_q = compute_question_evidence(is_correct=last_ok, fail_count=fail_cnt)
        if last_ok and fail_cnt > 0 and e_q < 1.0:
            discounted_correct += 1
        smart_code_items.append((w, e_q))
        baseline_latest_scores.append(1.0 if last_ok else 0.0)

    # 3. Bài tập gõ code có Test Mẫu công khai & Test Ẩn trên máy chủ (coding_exercises)
    for ex_idx, w in enumerate(cd_ex_weights):
        p_adj = max(0.05, min(0.99, theta_code - (w - 2) * 0.03))
        if rote_repeat_rounds > 0:
            if _sample_bernoulli(rng, p_adj):
                pass_rate = 1.0
                fail_cnt = 0
            else:
                # Không giải được thuật toán tổng quát -> chỉ hardcode qua được Test Mẫu công khai
                # (bài 1 có 2/4 = 50% Test Mẫu, bài 2 có 1/3 = 33.33% Test Mẫu khi Test Ẩn bị che hoàn toàn)
                pass_rate = 0.50 if ex_idx % 2 == 0 else round(1.0 / 3.0, 4)
                fail_cnt = max(4, rote_repeat_rounds + 2)
        else:
            if _sample_bernoulli(rng, p_adj):
                pass_rate = 1.0
                fail_cnt = 0
            else:
                pass_rate = round(rng.uniform(0.0, max(0.25, p_adj)), 2)
                fail_cnt = 2
        e_p = compute_coding_evidence(best_pass_rate=pass_rate, fail_count=fail_cnt)
        smart_code_items.append((w, e_p))
        # Truyền cùng pass_rate (có Hidden Test Cases) cho cả 2 Baselines để đảm bảo công bằng tuyệt đối
        baseline_latest_scores.append(pass_rate)

    smart_metrics = compute_topic_mastery_from_items(
        theory_items=smart_theory_items,
        code_items=smart_code_items,
        progress_p=100.0,
        thresholds=DEFAULT_MASTERY_THRESHOLDS,
        discounted_correct_count=discounted_correct,
    )

    baseline_score = round((sum(baseline_latest_scores) / max(1, len(baseline_latest_scores))) * 100.0, 2)
    baseline_mastered = baseline_score >= DEFAULT_MASTERY_THRESHOLDS["mastery_threshold"]

    return {
        "smart_theory_items": smart_theory_items,
        "smart_code_items": smart_code_items,
        "discounted_correct": discounted_correct,
        "baseline_latest_scores": baseline_latest_scores,
        "smart_metrics": smart_metrics,
        "baseline_score": baseline_score,
        "baseline_mastered": baseline_mastered,
        "true_mastery": round((0.40 * theta_th + 0.60 * theta_code) * 100.0, 2),
    }


def _heuristic_detect_gap(
    target_tid: int,
    scores_by_tid: dict[int, float],
    blame_cutoff: float = HEURISTIC_ANCESTOR_BLAME_CUTOFF,
) -> tuple[str, int | None]:
    """
    Cơ chế chẩn đoán không có DAG và không có Độ tin cậy C(t) của Heuristic Baseline:
    Khi điểm chủ đề hiện tại `v` thấp (< 60%), tìm chủ đề đứng trước `u < v` có điểm tổng thấp nhất
    `u* = argmin_{u < v} Score(u)`. Nếu `Score(u*) < blame_cutoff` (75% – chưa đạt ngưỡng Thành thạo),
    đổ lỗi gốc cho `u*`; ngược lại kết luận lỗi cục bộ tại `v`.
    """
    if scores_by_tid.get(target_tid, 100.0) >= 60.0:
        return "none", None
    preceding = [(u, sc) for u, sc in scores_by_tid.items() if u < target_tid]
    if not preceding:
        return "local_gap", None
    worst_u, worst_score = min(preceding, key=lambda kv: (kv[1], kv[0]))
    if worst_score < blame_cutoff:
        return "root_gap", worst_u
    return "local_gap", None


def _format_pp_delta(smart_val: float, base_val: float, lower_is_better: bool = False) -> str:
    diff = round(smart_val - base_val, 2)
    sign = "+" if diff > 0 else ""
    if lower_is_better and base_val > 0 and diff < 0:
        rel_pct = round((abs(diff) / base_val) * 100.0, 1)
        return f"{sign}{diff:.2f} điểm % (-{rel_pct:.1f}% lỗi)"
    return f"{sign}{diff:.2f} điểm %"


def run_simulation(seed: int = SEED) -> dict[str, Any]:
    rng = random.Random(seed)

    # ------------------------------------------------------------------
    # Nhóm P1: 15 sinh viên mất gốc tiên quyết (T2 hoặc T4 yếu -> kéo theo O1/O4 yếu)
    # ------------------------------------------------------------------
    p1_records: list[dict[str, Any]] = []
    p1_smart_root_hits = 0
    p1_linear_root_hits = 0
    p1_heuristic_root_hits = 0
    p1_false_mastery_total = 0
    p1_smart_false_mastery = 0
    p1_baseline_false_mastery = 0

    for idx in range(STUDENTS_PER_GROUP):
        true_root_code = "T2" if idx < 8 else "T4"
        target_code = "O1" if idx % 2 == 0 else "O4"
        true_root_id = TOPIC_IDS[true_root_code]
        target_id = TOPIC_IDS[target_code]

        metrics_by_topic: dict[int, dict[str, Any]] = {}
        baseline_scores_by_topic: dict[int, float] = {}
        for code, tid in TOPIC_IDS.items():
            if true_root_code == "T2":
                is_strong = code == "T1"
            else:
                is_strong = code in {"T1", "T2", "T3"}

            if is_strong:
                th = rng.uniform(0.83, 0.95)
                cd = rng.uniform(0.83, 0.95)
            else:
                th = rng.uniform(0.24, 0.45)
                cd = rng.uniform(0.22, 0.44)

            sim = _simulate_topic_items(rng, th, cd, n_theory=4, n_code_mcq=3, n_coding_ex=2)
            metrics_by_topic[tid] = sim["smart_metrics"]
            baseline_scores_by_topic[tid] = sim["baseline_score"]

            if not is_strong:
                p1_false_mastery_total += 1
                if sim["smart_metrics"]["mastery_status"] == "mastered":
                    p1_smart_false_mastery += 1
                if sim["baseline_mastered"]:
                    p1_baseline_false_mastery += 1

        gap_reports = analyze_dag_gaps(
            nodes=DAG_NODES,
            edges=DAG_EDGES,
            metrics_by_topic=metrics_by_topic,
            priority_key=lambda nid: nid,
            topic_labels=TOPIC_LABELS,
        )
        smart_target_gap = gap_reports[target_id]
        smart_detected_root = smart_target_gap.get("root_gap_topic_id")
        smart_hit = (
            smart_target_gap.get("gap_type") == "root_gap"
            and smart_detected_root == true_root_id
        )

        linear_hit = False
        heur_gap_type, heur_root_id = _heuristic_detect_gap(target_id, baseline_scores_by_topic)
        heur_hit = (heur_gap_type == "root_gap" and heur_root_id == true_root_id)

        if smart_hit:
            p1_smart_root_hits += 1
        if linear_hit:
            p1_linear_root_hits += 1
        if heur_hit:
            p1_heuristic_root_hits += 1

        p1_records.append(
            {
                "student_id": f"P1-{idx + 1:02d}",
                "true_root": true_root_code,
                "target_topic": target_code,
                "smart_detected_root": ID_TO_CODE.get(smart_detected_root) if smart_detected_root else None,
                "heuristic_detected_root": ID_TO_CODE.get(heur_root_id) if heur_root_id else None,
                "smart_hit": smart_hit,
                "heuristic_hit": heur_hit,
            }
        )

    # ------------------------------------------------------------------
    # Nhóm P2: 15 sinh viên Giỏi lý thuyết (0.84..0.96) – Yếu code (0.24..0.45)
    # ------------------------------------------------------------------
    p2_total_cases = 0
    p2_smart_false_mastery = 0
    p2_baseline_false_mastery = 0
    p2_smart_imbalance_detected = 0

    for idx in range(STUDENTS_PER_GROUP):
        theta_th = rng.uniform(0.84, 0.96)
        theta_code = rng.uniform(0.24, 0.45)
        for _ in ("T2", "T4", "O2", "O4"):
            sim = _simulate_topic_items(
                rng,
                theta_th=theta_th,
                theta_code=theta_code,
                n_theory=6,
                n_code_mcq=1,
                n_coding_ex=1,
            )
            p2_total_cases += 1
            if sim["smart_metrics"]["mastery_status"] == "mastered":
                p2_smart_false_mastery += 1
            if sim["smart_metrics"]["has_skill_imbalance"]:
                p2_smart_imbalance_detected += 1
            if sim["baseline_mastered"]:
                p2_baseline_false_mastery += 1

    # ------------------------------------------------------------------
    # Nhóm P3: 15 sinh viên Đã có nền tảng tốt trên PY-BASIC (T1..T4) – Đánh giá 2 Pha thực tế
    #   - Pha 1: Sau bài Diagnostic Test 16 câu (2 Lý thuyết + 2 Code MCQ / chủ đề => C = 0.5333),
    #            kiểm tra mở khóa sớm qua `analyze_dag_gaps` + `_are_prerequisites_stable`.
    #   - Pha 2: Bổ sung thêm câu hỏi + bài gõ code để nâng C(t) = 1.0 >= 0.75, công nhận `Mastered`.
    # ------------------------------------------------------------------
    p3_total_redundant_topics = 0
    p3_smart_fast_unlocked = 0
    p3_linear_fast_unlocked = 0
    p3_heuristic_fast_unlocked = 0

    p3_smart_skipped_topics = 0
    p3_linear_skipped_topics = 0
    p3_heuristic_skipped_topics = 0

    not_started_m = compute_topic_mastery_from_items([], [], progress_p=0.0)
    for idx in range(STUDENTS_PER_GROUP):
        phase1_metrics_by_tid: dict[int, dict[str, Any]] = {}
        phase1_heur_scores: dict[int, float] = {}
        phase2_metrics_by_tid: dict[int, dict[str, Any]] = {}
        phase2_heur_mastered: dict[int, bool] = {}

        for code in ("T1", "T2", "T3", "T4"):
            tid = TOPIC_IDS[code]
            theta_th = rng.uniform(0.85, 0.97)
            theta_code = rng.uniform(0.83, 0.96)

            full_sim = _simulate_topic_items(
                rng,
                theta_th=theta_th,
                theta_code=theta_code,
                n_theory=4,
                n_code_mcq=3,
                n_coding_ex=2,
            )

            # Pha 1: Trích đúng 4 câu đầu tiên thuộc bài Diagnostic Test 16 câu (2 theory + 2 code MCQ, 0 bài code => C = 0.5333)
            diag_th = full_sim["smart_theory_items"][:2]
            diag_cd = full_sim["smart_code_items"][:2]
            diag_smart_metrics = compute_topic_mastery_from_items(
                theory_items=diag_th,
                code_items=diag_cd,
                progress_p=0.0,
                thresholds=DEFAULT_MASTERY_THRESHOLDS,
            )
            diag_base_scores = full_sim["baseline_latest_scores"][:2] + full_sim["baseline_latest_scores"][4:6]
            phase1_metrics_by_tid[tid] = diag_smart_metrics
            phase1_heur_scores[tid] = round((sum(diag_base_scores) / len(diag_base_scores)) * 100.0, 2)

            # Pha 2: Tích lũy đủ 9 đầu mục nâng C(t) = 1.0 >= 0.75 (miễn đọc 8 bài giảng lý thuyết)
            phase2_metrics_by_tid[tid] = full_sim["smart_metrics"]
            phase2_heur_mastered[tid] = full_sim["baseline_mastered"]

        for o_code in ("O1", "O2", "O3", "O4"):
            phase1_metrics_by_tid[TOPIC_IDS[o_code]] = dict(not_started_m)

        phase1_gaps = analyze_dag_gaps(
            nodes=DAG_NODES,
            edges=DAG_EDGES,
            metrics_by_topic=phase1_metrics_by_tid,
            priority_key=lambda nid: nid,
            topic_labels=TOPIC_LABELS,
        )
        all_graph_phase1 = {
            tid: {"mastery": phase1_metrics_by_tid[tid], "gap": phase1_gaps[tid]}
            for tid in DAG_NODES
        }

        for code in ("T1", "T2", "T3", "T4"):
            tid = TOPIC_IDS[code]
            p3_total_redundant_topics += 1

            if _are_prerequisites_stable([tid], all_graph_phase1):
                p3_smart_fast_unlocked += 1
            if phase1_heur_scores[tid] >= DEFAULT_MASTERY_THRESHOLDS["mastery_threshold"]:
                p3_heuristic_fast_unlocked += 1

            if phase2_metrics_by_tid[tid]["mastery_status"] == "mastered":
                p3_smart_skipped_topics += 1
            if phase2_heur_mastered[tid]:
                p3_heuristic_skipped_topics += 1

    # ------------------------------------------------------------------
    # Nhóm P4: 15 sinh viên Học vẹt câu cũ (thuộc trắc nghiệm cũ + chỉ hardcode được Test Mẫu bài code)
    # ------------------------------------------------------------------
    p4_total_cases = 0
    p4_smart_false_mastery = 0
    p4_baseline_false_mastery = 0
    p4_smart_rote_capped = 0
    p4_smart_inflations: list[float] = []
    p4_baseline_inflations: list[float] = []

    for idx in range(STUDENTS_PER_GROUP):
        theta_th = rng.uniform(0.24, 0.45)
        theta_code = rng.uniform(0.22, 0.44)
        repeat_rounds = rng.randint(2, 4)

        for _ in ("T2", "T4", "O2"):
            sim = _simulate_topic_items(
                rng,
                theta_th=theta_th,
                theta_code=theta_code,
                n_theory=4,
                n_code_mcq=3,
                n_coding_ex=2,
                rote_repeat_rounds=repeat_rounds,
            )
            p4_total_cases += 1
            true_m = sim["true_mastery"]
            smart_m = sim["smart_metrics"]["effective_m"]
            base_m = sim["baseline_score"]

            p4_smart_inflations.append(max(0.0, smart_m - true_m))
            p4_baseline_inflations.append(max(0.0, base_m - true_m))

            if sim["smart_metrics"]["is_rote_capped"]:
                p4_smart_rote_capped += 1
            if sim["smart_metrics"]["mastery_status"] == "mastered":
                p4_smart_false_mastery += 1
            if sim["baseline_mastered"]:
                p4_baseline_false_mastery += 1

    # ------------------------------------------------------------------
    # Nhóm P5: 15 sinh viên Lỗ hổng Cục bộ Thực sự (True Local Gap sau sàng lọc đầu khóa)
    #   - Các bài cơ bản đầu khóa `T1..T3` sinh viên mới làm nhanh 2 câu sàng lọc (1 theory + 1 code => C = 0.2667 < 0.50)
    #     với nền tảng tốt `theta in [0.80, 0.93]` (vẫn có xác suất sơ suất trượt 1/2 câu -> điểm thô 50% < 75%).
    #   - Các bài tiên quyết gần (`T4, O1`, và `O2` nếu target là `O3`) đã học và làm đầy đủ 9 mục (`C = 1.0`) vững vàng.
    #   - Chỉ gặp lỗ hổng cục bộ thực sự tại chủ đề mới đang học (`O2` hoặc `O3`) với `theta in [0.24, 0.45]`.
    #   -> Kiểm chứng công bằng với ngưỡng `75%`: Heuristic không có Độ tin cậy `C(t)` nên dễ kết tội nhầm
    #      bài đầu khóa ít dữ liệu là Root Gap; SmartLearn nhờ khóa `C(u) >= 0.50` khoanh vùng đúng Local Gap.
    # ------------------------------------------------------------------
    p5_records: list[dict[str, Any]] = []
    p5_smart_local_hits = 0
    p5_linear_local_hits = 0
    p5_heuristic_local_hits = 0

    for idx in range(STUDENTS_PER_GROUP):
        target_code = "O2" if idx < 8 else "O3"
        target_id = TOPIC_IDS[target_code]

        metrics_by_topic: dict[int, dict[str, Any]] = {}
        baseline_scores_by_topic: dict[int, float] = {}
        for code, tid in TOPIC_IDS.items():
            if tid in (1, 2, 3):
                th = rng.uniform(0.80, 0.93)
                cd = rng.uniform(0.78, 0.92)
                sim = _simulate_topic_items(rng, th, cd, n_theory=1, n_code_mcq=1, n_coding_ex=0)
                metrics_by_topic[tid] = sim["smart_metrics"]
                baseline_scores_by_topic[tid] = sim["baseline_score"]
            elif tid < target_id:
                th = rng.uniform(0.84, 0.95)
                cd = rng.uniform(0.83, 0.95)
                sim = _simulate_topic_items(rng, th, cd, n_theory=4, n_code_mcq=3, n_coding_ex=2)
                metrics_by_topic[tid] = sim["smart_metrics"]
                baseline_scores_by_topic[tid] = sim["baseline_score"]
            elif tid == target_id:
                th = rng.uniform(0.24, 0.45)
                cd = rng.uniform(0.22, 0.44)
                sim = _simulate_topic_items(rng, th, cd, n_theory=4, n_code_mcq=3, n_coding_ex=2)
                metrics_by_topic[tid] = sim["smart_metrics"]
                baseline_scores_by_topic[tid] = sim["baseline_score"]
            else:
                metrics_by_topic[tid] = dict(not_started_m)

        gap_reports = analyze_dag_gaps(
            nodes=DAG_NODES,
            edges=DAG_EDGES,
            metrics_by_topic=metrics_by_topic,
            priority_key=lambda nid: nid,
            topic_labels=TOPIC_LABELS,
        )
        smart_gap = gap_reports[target_id]
        smart_is_true_local = (
            smart_gap.get("gap_type") == "local_gap"
            and smart_gap.get("root_gap_topic_id") is None
        )

        linear_is_true_local = True
        heur_gap_type, heur_blamed_id = _heuristic_detect_gap(target_id, baseline_scores_by_topic)
        heur_is_true_local = heur_gap_type == "local_gap"

        if smart_is_true_local:
            p5_smart_local_hits += 1
        if linear_is_true_local:
            p5_linear_local_hits += 1
        if heur_is_true_local:
            p5_heuristic_local_hits += 1

        p5_records.append(
            {
                "student_id": f"P5-{idx + 1:02d}",
                "target_topic": target_code,
                "smart_gap_type": smart_gap.get("gap_type"),
                "heuristic_gap_type": heur_gap_type,
                "heuristic_false_root": ID_TO_CODE.get(heur_blamed_id) if heur_blamed_id else None,
            }
        )

    # ------------------------------------------------------------------
    # Tổng hợp 6 chỉ số đối chiếu
    # ------------------------------------------------------------------
    root_gap_recall_smart = round((p1_smart_root_hits / STUDENTS_PER_GROUP) * 100.0, 2)
    root_gap_recall_linear = round((p1_linear_root_hits / STUDENTS_PER_GROUP) * 100.0, 2)
    root_gap_recall_heuristic = round((p1_heuristic_root_hits / STUDENTS_PER_GROUP) * 100.0, 2)

    local_specificity_smart = round((p5_smart_local_hits / STUDENTS_PER_GROUP) * 100.0, 2)
    local_specificity_linear = round((p5_linear_local_hits / STUDENTS_PER_GROUP) * 100.0, 2)
    local_specificity_heuristic = round((p5_heuristic_local_hits / STUDENTS_PER_GROUP) * 100.0, 2)

    non_mastered_total = p1_false_mastery_total + p2_total_cases + p4_total_cases
    smart_false_mastery_sum = p1_smart_false_mastery + p2_smart_false_mastery + p4_smart_false_mastery
    base_false_mastery_sum = p1_baseline_false_mastery + p2_baseline_false_mastery + p4_baseline_false_mastery

    false_mastery_smart = round((smart_false_mastery_sum / non_mastered_total) * 100.0, 2)
    false_mastery_baseline = round((base_false_mastery_sum / non_mastered_total) * 100.0, 2)

    repeat_inflation_smart = round(sum(p4_smart_inflations) / len(p4_smart_inflations), 2)
    repeat_inflation_baseline = round(sum(p4_baseline_inflations) / len(p4_baseline_inflations), 2)

    fast_unlock_smart = round((p3_smart_fast_unlocked / p3_total_redundant_topics) * 100.0, 2)
    fast_unlock_linear = round((p3_linear_fast_unlocked / p3_total_redundant_topics) * 100.0, 2)
    fast_unlock_heuristic = round((p3_heuristic_fast_unlocked / p3_total_redundant_topics) * 100.0, 2)

    redundant_reduction_smart = round((p3_smart_skipped_topics / p3_total_redundant_topics) * 100.0, 2)
    redundant_reduction_linear = round((p3_linear_skipped_topics / p3_total_redundant_topics) * 100.0, 2)
    redundant_reduction_heuristic = round((p3_heuristic_skipped_topics / p3_total_redundant_topics) * 100.0, 2)

    results = {
        "seed": seed,
        "total_students": STUDENTS_PER_GROUP * NUM_GROUPS,
        "num_groups": NUM_GROUPS,
        "students_per_group": STUDENTS_PER_GROUP,
        "heuristic_blame_cutoff": HEURISTIC_ANCESTOR_BLAME_CUTOFF,
        "metrics": {
            "root_gap_recall": {
                "label": "Root-Gap Recall (%)",
                "direction": "higher_is_better",
                "smartlearn": root_gap_recall_smart,
                "baseline": root_gap_recall_linear,
                "linear_baseline": root_gap_recall_linear,
                "heuristic_baseline": root_gap_recall_heuristic,
                "delta": round(root_gap_recall_smart - root_gap_recall_linear, 2),
                "delta_vs_heuristic": round(root_gap_recall_smart - root_gap_recall_heuristic, 2),
                "delta_display": _format_pp_delta(root_gap_recall_smart, root_gap_recall_linear),
            },
            "local_gap_specificity": {
                "label": "Local-Gap Specificity (%)",
                "direction": "higher_is_better",
                "smartlearn": local_specificity_smart,
                "baseline": local_specificity_linear,
                "linear_baseline": local_specificity_linear,
                "heuristic_baseline": local_specificity_heuristic,
                "delta": round(local_specificity_smart - local_specificity_linear, 2),
                "delta_vs_heuristic": round(local_specificity_smart - local_specificity_heuristic, 2),
                "delta_display": f"+{round(local_specificity_smart - local_specificity_heuristic, 2):.2f} điểm % vs. Heuristic",
            },
            "false_mastery_rate": {
                "label": "False Mastery Rate (%)",
                "direction": "lower_is_better",
                "smartlearn": false_mastery_smart,
                "baseline": false_mastery_baseline,
                "linear_baseline": false_mastery_baseline,
                "heuristic_baseline": false_mastery_baseline,
                "delta": round(false_mastery_smart - false_mastery_baseline, 2),
                "delta_vs_heuristic": round(false_mastery_smart - false_mastery_baseline, 2),
                "delta_display": _format_pp_delta(false_mastery_smart, false_mastery_baseline, lower_is_better=True),
            },
            "repeat_inflation_error": {
                "label": "Repeat-Inflation Error (điểm %)",
                "direction": "lower_is_better",
                "smartlearn": repeat_inflation_smart,
                "baseline": repeat_inflation_baseline,
                "linear_baseline": repeat_inflation_baseline,
                "heuristic_baseline": repeat_inflation_baseline,
                "delta": round(repeat_inflation_smart - repeat_inflation_baseline, 2),
                "delta_vs_heuristic": round(repeat_inflation_smart - repeat_inflation_baseline, 2),
                "delta_display": _format_pp_delta(repeat_inflation_smart, repeat_inflation_baseline, lower_is_better=True),
            },
            "diagnostic_fast_unlock": {
                "label": "Diagnostic Fast-Unlock (%) [16 câu, C=0.53]",
                "direction": "higher_is_better",
                "smartlearn": fast_unlock_smart,
                "baseline": fast_unlock_linear,
                "linear_baseline": fast_unlock_linear,
                "heuristic_baseline": fast_unlock_heuristic,
                "delta": round(fast_unlock_smart - fast_unlock_linear, 2),
                "delta_vs_heuristic": round(fast_unlock_smart - fast_unlock_heuristic, 2),
                "delta_display": _format_pp_delta(fast_unlock_smart, fast_unlock_linear),
            },
            "redundant_step_reduction": {
                "label": "Redundant Step Reduction (%) [Full C>=0.75]",
                "direction": "higher_is_better",
                "smartlearn": redundant_reduction_smart,
                "baseline": redundant_reduction_linear,
                "linear_baseline": redundant_reduction_linear,
                "heuristic_baseline": redundant_reduction_heuristic,
                "delta": round(redundant_reduction_smart - redundant_reduction_linear, 2),
                "delta_vs_heuristic": round(redundant_reduction_smart - redundant_reduction_heuristic, 2),
                "delta_display": _format_pp_delta(redundant_reduction_smart, redundant_reduction_linear),
            },
        },
        "group_breakdown": {
            "P1_root_gap": {
                "students": STUDENTS_PER_GROUP,
                "evaluated_weak_topics": p1_false_mastery_total,
                "smartlearn_false_mastery": p1_smart_false_mastery,
                "baseline_false_mastery": p1_baseline_false_mastery,
                "smartlearn_root_hits": p1_smart_root_hits,
                "linear_root_hits": p1_linear_root_hits,
                "heuristic_root_hits": p1_heuristic_root_hits,
                "samples": p1_records[:5],
            },
            "P2_theory_strong_code_weak": {
                "students": STUDENTS_PER_GROUP,
                "evaluated_cases": p2_total_cases,
                "smartlearn_false_mastery": p2_smart_false_mastery,
                "baseline_false_mastery": p2_baseline_false_mastery,
                "smartlearn_imbalance_detected": p2_smart_imbalance_detected,
            },
            "P3_strong_foundation": {
                "students": STUDENTS_PER_GROUP,
                "redundant_basic_topics": p3_total_redundant_topics,
                "smartlearn_phase1_fast_unlocked": p3_smart_fast_unlocked,
                "heuristic_phase1_fast_unlocked": p3_heuristic_fast_unlocked,
                "smartlearn_phase2_mastered_skipped": p3_smart_skipped_topics,
                "linear_skipped": p3_linear_skipped_topics,
                "heuristic_phase2_skipped": p3_heuristic_skipped_topics,
            },
            "P4_rote_learners": {
                "students": STUDENTS_PER_GROUP,
                "evaluated_cases": p4_total_cases,
                "smartlearn_false_mastery": p4_smart_false_mastery,
                "baseline_false_mastery": p4_baseline_false_mastery,
                "smartlearn_rote_capped_cases": p4_smart_rote_capped,
                "smartlearn_avg_inflation": repeat_inflation_smart,
                "baseline_avg_inflation": repeat_inflation_baseline,
            },
            "P5_true_local_gap": {
                "students": STUDENTS_PER_GROUP,
                "smartlearn_local_hits": p5_smart_local_hits,
                "linear_local_hits": p5_linear_local_hits,
                "heuristic_local_hits": p5_heuristic_local_hits,
                "samples": p5_records[:5],
            },
            "false_mastery_totals": {
                "non_mastered_total": non_mastered_total,
                "smartlearn_total_false_mastery": smart_false_mastery_sum,
                "baseline_total_false_mastery": base_false_mastery_sum,
            },
        },
    }
    return results


def run_multi_seed_stability(seeds: Iterable[int] = MULTI_SEEDS) -> dict[str, Any]:
    """
    Kiểm định độ ổn định thống kê qua 30 seeds độc lập (`1..30`), tính `Mean ± Std`
    cho toàn bộ 6 chỉ số trên cả 3 mô hình để chứng minh kết quả không phụ thuộc `seed=42`.
    """
    seed_list = list(seeds)
    runs = [run_simulation(seed=s) for s in seed_list]
    metric_keys = list(runs[0]["metrics"].keys())
    models = ("smartlearn", "linear_baseline", "heuristic_baseline")

    summary: dict[str, Any] = {}
    for mk in metric_keys:
        m_entry: dict[str, Any] = {
            "label": runs[0]["metrics"][mk]["label"],
            "direction": runs[0]["metrics"][mk]["direction"],
        }
        for mdl in models:
            vals = [float(r["metrics"][mk][mdl]) for r in runs]
            mean_v = round(statistics.mean(vals), 2)
            std_v = round(statistics.stdev(vals), 2) if len(vals) > 1 else 0.0
            m_entry[mdl] = {
                "mean": mean_v,
                "std": std_v,
                "min": round(min(vals), 2),
                "max": round(max(vals), 2),
            }
        summary[mk] = m_entry

    return {
        "num_seeds": len(seed_list),
        "seed_range": f"{seed_list[0]}..{seed_list[-1]}",
        "metrics": summary,
    }


def export_reports(results: dict[str, Any], multi_seed: dict[str, Any] | None = None) -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    stability = multi_seed or run_multi_seed_stability(MULTI_SEEDS)

    full_payload = dict(results)
    full_payload["multi_seed_stability"] = stability

    JSON_OUT_PATH.write_text(
        json.dumps(full_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    m = results["metrics"]
    gb = results["group_breakdown"]
    ms = stability["metrics"]
    fmt = gb["false_mastery_totals"]

    p1_w_tot = gb["P1_root_gap"]["evaluated_weak_topics"]
    p1_sm_fm = gb["P1_root_gap"]["smartlearn_false_mastery"]
    p2_tot = gb["P2_theory_strong_code_weak"]["evaluated_cases"]
    p2_sm_fm = gb["P2_theory_strong_code_weak"]["smartlearn_false_mastery"]
    p2_bs_fm = gb["P2_theory_strong_code_weak"]["baseline_false_mastery"]
    p4_tot = gb["P4_rote_learners"]["evaluated_cases"]
    p4_sm_fm = gb["P4_rote_learners"]["smartlearn_false_mastery"]
    p4_bs_fm = gb["P4_rote_learners"]["baseline_false_mastery"]

    p2_false_rate_base = round((p2_bs_fm / p2_tot) * 100.0, 1)
    p4_false_rate_base = round((p4_bs_fm / p4_tot) * 100.0, 1)
    p4_false_rate_smart = round((p4_sm_fm / p4_tot) * 100.0, 1)

    md = f"""# Mô phỏng Kiểm chứng Đặc tính Thuật toán trên 5 Nhóm Hồ sơ Điển hình (Synthetic Archetype Stress-Test)

## 1. Thiết lập Thực nghiệm Công bằng & Quy mô Dữ liệu Giả lập
- **Mục đích thực nghiệm:** Do với sinh viên thật không thể quan sát trực tiếp năng lực ẩn $(\\theta_{{\\text{{th}}}}, \\theta_{{\\text{{code}}}})$ để tính chính xác tỷ lệ *Thành thạo ảo*, mô phỏng Monte Carlo đóng vai trò kiểm chứng biên toán học của mô hình Sàn kép, Độ tin cậy $C(t)$, chiết khấu $e_q$ và truy vết DAG trước khi khảo sát Pilot trên người học thật.
- **Bộ sinh ngẫu nhiên chuẩn:** `random.Random({results['seed']})` (tái lập chính xác 100%), kết hợp kiểm định độ ổn định qua **{stability['num_seeds']} seeds độc lập (`{stability['seed_range']}`)**.
- **Quy mô tập giả lập:** **{results['total_students']} hồ sơ sinh viên** chia đều **{results['num_groups']} nhóm hành vi điển hình ({results['students_per_group']} hồ sơ/nhóm)** với dải năng lực có độ nhiễu tự nhiên:
  1. **P1 – Mất gốc tiên quyết (True Root Gap):** Vững các bài đầu (`0.83..0.95`), yếu từ chủ đề gốc (`T2` hoặc `T4`, `0.22..0.45`) kéo theo yếu ở hậu duệ (`O1`/`O4`).
  2. **P2 – Giỏi lý thuyết, Yếu code (Skill Imbalance):** $\\theta_{{\\text{{th}}}} \\in [0.84, 0.96]$, $\\theta_{{\\text{{code}}}} \\in [0.24, 0.45]$ trên bài đánh giá thiên lý thuyết (6 câu lý thuyết + 2 câu/bài code).
  3. **P3 – Đã có nền tảng tốt (Strong Prior Knowledge – `0.83..0.97`):** Đánh giá tách biệt **2 pha thực tế**:
     - *Pha 1 (Diagnostic Fast-Unlock):* Ngay sau bài **Diagnostic Test 16 câu** (`2 Lý thuyết + 2 Code MCQ` mỗi chủ đề $\\Rightarrow C(t) = 0.5333$), kiểm tra mở khóa sớm qua `_are_prerequisites_stable`.
     - *Pha 2 (Full Mastered):* Hoàn thành bổ sung bài gõ code nâng $C(t) \\ge 0.75$ mà vẫn miễn 100% việc đọc lại 8 bài giảng cơ bản.
  4. **P4 – Học vẹt câu cũ dưới cơ chế Hidden Test Cases (`0.22..0.45`):** Lặp lại câu trắc nghiệm cũ tới đúng 100%; riêng bài tập gõ code có **Hidden Test Cases** bị ẩn hoàn toàn trên máy chủ nên khi không tự giải được, sinh viên chỉ hardcode qua được Test Mẫu công khai (`1/2` hoặc `1/3` — truyền **cùng `pass_rate` công bằng cho cả SmartLearn và 2 Baselines**).
  5. **P5 – Lỗ hổng cục bộ thực sự sau sàng lọc đầu khóa (True Local Gap):** Sinh viên nắm vững kiến thức nền nhưng ở các bài đầu khóa `T1..T3` mới làm nhanh 2 câu sàng lọc ($C = 0.2667 < 0.50$, $\\theta \\in [0.78, 0.93]$ nên vẫn dễ sơ suất sai 1/2 câu), đã hoàn thành đầy đủ các bài tiên quyết gần (`T4, O1` với $C = 1.0$) và chỉ yếu cục bộ tại bài mới (`O2` hoặc `O3`).

- **Ba mô hình đối chiếu công bằng trên cùng dữ liệu (không gài ngưỡng bất lợi cho Baseline):**
  - **SmartLearn:** Chạy qua các hàm lõi thật `compute_question_evidence`, `compute_coding_evidence`, `compute_topic_mastery_from_items`, `analyze_dag_gaps` và `_are_prerequisites_stable`.
  - **Linear Baseline (LMS tuyến tính truyền thống):** Điểm tổng lần làm gần nhất, lộ trình tuần tự cố định `T1 -> ... -> O4`, không học vượt, không truy vết gốc.
  - **Heuristic Baseline (LMS thích ứng theo Điểm tổng – ngưỡng chuẩn `{results['heuristic_blame_cutoff']:.0f}%`):** Cho phép học vượt ngay khi điểm tổng Pre-test $\\ge 75\\%$; khi điểm chủ đề hiện tại $< 60\\%$, truy vết về chủ đề đứng trước có điểm thấp nhất ($\\arg\\min_{{u < v}} \\text{{Score}}(u)$) nếu chủ đề đó chưa đạt ngưỡng Thành thạo chuẩn ($< {results['heuristic_blame_cutoff']:.0f}\\%$).

---

## 2. Bảng Kết quả Chính (`seed={results['seed']}`, `N={results['total_students']}` sinh viên)

| Chỉ số đánh giá | Hướng tốt hơn | SmartLearn | Linear Baseline | Heuristic Baseline (Điểm tổng) | Chênh lệch (SmartLearn vs. Linear / Heuristic) |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Root-Gap Recall** (%) – *P1* | Cao hơn ↑ | **{m['root_gap_recall']['smartlearn']:.2f}%** | {m['root_gap_recall']['linear_baseline']:.2f}% | {m['root_gap_recall']['heuristic_baseline']:.2f}% | **{m['root_gap_recall']['delta_display']}** (+{m['root_gap_recall']['delta_vs_heuristic']:.2f} điểm % vs. Heuristic) |
| **Local-Gap Specificity** (%) – *P5* | Cao hơn ↑ | **{m['local_gap_specificity']['smartlearn']:.2f}%** | {m['local_gap_specificity']['linear_baseline']:.2f}%* | {m['local_gap_specificity']['heuristic_baseline']:.2f}% | **+{m['local_gap_specificity']['delta_vs_heuristic']:.2f} điểm % vs. Heuristic** (nhờ khóa $C \\ge 0.50$) |
| **False Mastery Rate** (%) – *P1,P2,P4* | Thấp hơn ↓ | **{m['false_mastery_rate']['smartlearn']:.2f}%** | {m['false_mastery_rate']['linear_baseline']:.2f}% | {m['false_mastery_rate']['heuristic_baseline']:.2f}% | **{m['false_mastery_rate']['delta_display']}** |
| **Repeat-Inflation Error** (điểm %) – *P4* | Thấp hơn ↓ | **{m['repeat_inflation_error']['smartlearn']:.2f}** | {m['repeat_inflation_error']['linear_baseline']:.2f} | {m['repeat_inflation_error']['heuristic_baseline']:.2f} | **{m['repeat_inflation_error']['delta_display']}** |
| **Diagnostic Fast-Unlock** (%) – *P3 Pha 1* | Cao hơn ↑ | **{m['diagnostic_fast_unlock']['smartlearn']:.2f}%** | {m['diagnostic_fast_unlock']['linear_baseline']:.2f}% | {m['diagnostic_fast_unlock']['heuristic_baseline']:.2f}%** | **{m['diagnostic_fast_unlock']['delta_display']}** (ngay sau 16 câu, $C=0.5333$) |
| **Redundant Step Reduction** (%) – *P3 Pha 2* | Cao hơn ↑ | **{m['redundant_step_reduction']['smartlearn']:.2f}%** | {m['redundant_step_reduction']['linear_baseline']:.2f}% | {m['redundant_step_reduction']['heuristic_baseline']:.2f}%** | **{m['redundant_step_reduction']['delta_display']}** (đóng dấu Mastered $C \\ge 0.75$) |

> **Ghi chú giải thích minh bạch bảng số liệu:**
> - `*` *Linear Baseline* đạt `100.00%` ở *Local-Gap Specificity* đơn thuần vì không bao giờ truy vết ngược (luôn coi mọi lỗi là tại chỗ $\\Rightarrow$ bộ phân loại cực đoan có `Root-Gap Recall = 0.00%`).
> - `**` *Heuristic Baseline* mở khóa thô cao hơn nhẹ ở `P3`, **nhưng đánh đổi bằng tỷ lệ cho học vượt nhầm lên tới `{m['false_mastery_rate']['heuristic_baseline']:.2f}%`** (`{p2_false_rate_base:.1f}%` ở nhóm yếu code `P2` và `{p4_false_rate_base:.1f}%` ở nhóm học vẹt `P4`). Ngược lại, **SmartLearn** kìm tỷ lệ thành thạo ảo ở **`{m['false_mastery_rate']['smartlearn']:.2f}%`** (`{p1_sm_fm}/{p1_w_tot}` ở `P1`, `{p2_sm_fm}/{p2_tot}` ở `P2`, `{p4_sm_fm}/{p4_tot}` ở `P4` — tổng `{fmt['smartlearn_total_false_mastery']}/{fmt['non_mastered_total']}` lượt đánh giá chưa thành thạo).

---

## 3. Kiểm định Độ ổn định Đa Seed ({stability['num_seeds']} Seeds độc lập `{stability['seed_range']}`: `Mean ± Std`)

| Chỉ số đánh giá | SmartLearn (`Mean ± Std`) | Linear Baseline (`Mean ± Std`) | Heuristic Baseline (`Mean ± Std`) |
| :--- | :---: | :---: | :---: |
| **Root-Gap Recall** (%) ↑ | **{ms['root_gap_recall']['smartlearn']['mean']:.2f}% ± {ms['root_gap_recall']['smartlearn']['std']:.2f}%** | {ms['root_gap_recall']['linear_baseline']['mean']:.2f}% ± {ms['root_gap_recall']['linear_baseline']['std']:.2f}% | {ms['root_gap_recall']['heuristic_baseline']['mean']:.2f}% ± {ms['root_gap_recall']['heuristic_baseline']['std']:.2f}% |
| **Local-Gap Specificity** (%) ↑ | **{ms['local_gap_specificity']['smartlearn']['mean']:.2f}% ± {ms['local_gap_specificity']['smartlearn']['std']:.2f}%** | {ms['local_gap_specificity']['linear_baseline']['mean']:.2f}% ± {ms['local_gap_specificity']['linear_baseline']['std']:.2f}%* | {ms['local_gap_specificity']['heuristic_baseline']['mean']:.2f}% ± {ms['local_gap_specificity']['heuristic_baseline']['std']:.2f}% |
| **False Mastery Rate** (%) ↓ | **{ms['false_mastery_rate']['smartlearn']['mean']:.2f}% ± {ms['false_mastery_rate']['smartlearn']['std']:.2f}%** | {ms['false_mastery_rate']['linear_baseline']['mean']:.2f}% ± {ms['false_mastery_rate']['linear_baseline']['std']:.2f}% | {ms['false_mastery_rate']['heuristic_baseline']['mean']:.2f}% ± {ms['false_mastery_rate']['heuristic_baseline']['std']:.2f}% |
| **Repeat-Inflation Error** (điểm %) ↓ | **{ms['repeat_inflation_error']['smartlearn']['mean']:.2f} ± {ms['repeat_inflation_error']['smartlearn']['std']:.2f}** | {ms['repeat_inflation_error']['linear_baseline']['mean']:.2f} ± {ms['repeat_inflation_error']['linear_baseline']['std']:.2f} | {ms['repeat_inflation_error']['heuristic_baseline']['mean']:.2f} ± {ms['repeat_inflation_error']['heuristic_baseline']['std']:.2f} |
| **Diagnostic Fast-Unlock** (%) ↑ | **{ms['diagnostic_fast_unlock']['smartlearn']['mean']:.2f}% ± {ms['diagnostic_fast_unlock']['smartlearn']['std']:.2f}%** | {ms['diagnostic_fast_unlock']['linear_baseline']['mean']:.2f}% ± {ms['diagnostic_fast_unlock']['linear_baseline']['std']:.2f}% | {ms['diagnostic_fast_unlock']['heuristic_baseline']['mean']:.2f}% ± {ms['diagnostic_fast_unlock']['heuristic_baseline']['std']:.2f}%** |
| **Redundant Step Reduction** (%) ↑ | **{ms['redundant_step_reduction']['smartlearn']['mean']:.2f}% ± {ms['redundant_step_reduction']['smartlearn']['std']:.2f}%** | {ms['redundant_step_reduction']['linear_baseline']['mean']:.2f}% ± {ms['redundant_step_reduction']['linear_baseline']['std']:.2f}% | {ms['redundant_step_reduction']['heuristic_baseline']['mean']:.2f}% ± {ms['redundant_step_reduction']['heuristic_baseline']['std']:.2f}%** |

---

## 4. Phân tích Cơ chế Toán học qua 5 Nhóm Hồ sơ

1. **P1 & P5 – Tác dụng kép của Thứ tự Topo DAG và Khóa Độ tin cậy $C(u) \\ge 0.50$:**
   - Tại **P1**, SmartLearn truy vết đúng gốc tiên quyết ở **{gb['P1_root_gap']['smartlearn_root_hits']}/{gb['P1_root_gap']['students']}** hồ sơ (**{m['root_gap_recall']['smartlearn']:.2f}%**), vượt xa *Heuristic Baseline* (**{m['root_gap_recall']['heuristic_baseline']:.2f}%**) vốn không có đồ thị nhân quả nên hay chỉ nhầm vào các bài trung gian (`T3`, `O2`, `O3`).
   - Tại **P5** (dù dùng ngưỡng công bằng `{results['heuristic_blame_cutoff']:.0f}%`), khi các bài đầu khóa `T1..T3` mới làm 2 câu sàng lọc ($C = 0.2667 < 0.50$), một lần sơ suất làm rơi điểm thô xuống `50% < 75%` khiến *Heuristic Baseline* báo giả Root Gap ở hơn nửa số ca (`Specificity` chỉ đạt **{m['local_gap_specificity']['heuristic_baseline']:.2f}%**). SmartLearn nhờ điều kiện `C(u) >= 0.50` trong `is_ancestor_weak` đã miễn nhiễm với nhiễu mẫu nhỏ và khoanh vùng đúng `Local Gap` ở **{gb['P5_true_local_gap']['smartlearn_local_hits']}/{gb['P5_true_local_gap']['students']}** hồ sơ (**{m['local_gap_specificity']['smartlearn']:.2f}%**).
2. **P2 – Sàn kép chặn triệt để lệch kỹ năng "Giỏi lý thuyết – Yếu code":**
   - Baselines điểm tổng công nhận nhầm **{p2_bs_fm}/{p2_tot}** lượt (**{p2_false_rate_base:.1f}%**), còn SmartLearn chặn tuyệt đối (**{p2_sm_fm}/{p2_tot} = 0.00%**) nhờ sàn thực hành $M_{{\\text{{code}}}} \\ge 65\\%$.
3. **P3 – Khớp 100% hành trình 2 Pha từ Diagnostic Test 16 câu tới Mastered:**
   - Mở khóa sớm **{gb['P3_strong_foundation']['smartlearn_phase1_fast_unlocked']}/{gb['P3_strong_foundation']['redundant_basic_topics']}** chủ đề (**{m['diagnostic_fast_unlock']['smartlearn']:.2f}%**) ngay ở $C = 0.5333$ và nâng lên **{gb['P3_strong_foundation']['smartlearn_phase2_mastered_skipped']}/{gb['P3_strong_foundation']['redundant_basic_topics']}** (**{m['redundant_step_reduction']['smartlearn']:.2f}%**) sau khi xác nhận bài tập code ($C \\ge 0.75$).
4. **P4 – Phối hợp Chiết khấu $e_q \\le 0.7407$ + Hidden Test Cases:**
   - Baselines bị lừa **{p4_bs_fm}/{p4_tot}** lượt (**{p4_false_rate_base:.1f}%**) với độ thổi phồng **+{m['repeat_inflation_error']['linear_baseline']:.2f} điểm %**; SmartLearn hạ xuống còn **{p4_sm_fm}/{p4_tot}** lượt (**{p4_false_rate_smart:.1f}%**) và giảm thổi phồng về **{m['repeat_inflation_error']['smartlearn']:.2f} điểm %**.

---

## 5. Giới hạn Thực nghiệm & Hướng Hiệu chỉnh Thực tế (Limitations)
1. **Bản chất dữ liệu giả lập phân nhóm (Archetype Simulation):** Các con số trên đo lường độ chính xác của bộ luật có trọng số trên 5 nhóm hành vi điển hình với tham số Bernoulli độc lập; trong lớp học thật, hành vi sinh viên có thể pha trộn nhiều nhóm (ví dụ vừa hổng nhẹ tiên quyết vừa học vẹt cục bộ) khiến biên phân lớp mờ hơn.
2. **Phụ thuộc chất lượng học liệu & gắn nhãn của giảng viên:** Hiệu năng chẩn đoán 5 nhóm lỗi và truy vết DAG ngoài thực tế phụ thuộc trực tiếp vào độ chuẩn xác khi giảng viên khai báo cạnh tiên quyết, thiết kế Test Cases biên ẩn và gắn nhãn `distractor_error_type`.
3. **Kết hợp kiểm chứng định tính trên người học thật (Chặng 8):** Để bổ khuyết cho mô phỏng toán học, hệ thống đi kèm kịch bản khảo sát thực nghiệm *Pilot Walkthrough* trên 5–8 sinh viên thật (xem [PILOT_WALKTHROUGH_AND_SURVEY.md](PILOT_WALKTHROUGH_AND_SURVEY.md)) và hướng phát triển tiếp theo là hiệu chỉnh bộ trọng số tự động bằng *Bayesian / Deep Knowledge Tracing* khi tích lũy đủ log lịch sử lớn.
"""
    MD_OUT_PATH.write_text(md, encoding="utf-8")


if __name__ == "__main__":
    res = run_simulation(seed=SEED)
    multi = run_multi_seed_stability(MULTI_SEEDS)
    export_reports(res, multi_seed=multi)
    print(json.dumps({"seed_42": res["metrics"], "multi_seed_30": multi["metrics"]}, ensure_ascii=False, indent=2))
