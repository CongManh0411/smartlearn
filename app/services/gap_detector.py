"""
Thuật toán Phát hiện Lỗ hổng Kiến thức Gốc (Knowledge Gap Detection) trên Đồ thị DAG Tiên quyết
và Đồng bộ Lịch sử Bản chụp Năng lực (`mastery_snapshots`) – Chặng 4.

Bám sát Mục 7.2 Đề xuất Đề tài SmartLearn:
Trên đồ thị tiên quyết G = (V, E), chỉ số tác động chặn của chủ đề u là:
    B(u) = |Desc(u)| / (|V| - 1)

Khi sinh viên gặp kết quả thấp tại chủ đề v (M(v) < 60 hoặc M_code(v) < 50):
1. Duyệt ngược tập tổ tiên Anc(v) theo BFS/DFS ngược (hỗ trợ cả cạnh tiên quyết liên môn như PY-BASIC:T4 -> PY-OOP:O1).
2. Nếu tồn tại cha trực tiếp u in Pred(v) chưa đủ dữ liệu (C(u) < 0.50), đề xuất bài Mini-Check 4 câu tại u.
3. Xác định tập tổ tiên yếu:
       W(v) = { u in Anc(v) | C(u) >= 0.50 and (M(u) < 60 or M_code(u) < 55) }
   (loại trừ nhiễu giả khi C(u) in [0.50, 0.75) nhưng sinh viên đạt chuẩn thành thạo tuyệt đối M_raw >= 75,
   M_th >= 60, M_code >= 65 trên toàn bộ các câu đã làm).
   - Nếu W(v) != empty: chọn u* in W(v) có thứ tự topo nhỏ nhất (gần gốc nhất) làm `root_gap`.
   - Nếu W(v) == empty: kết luận v là `local_gap`.
4. Nếu v không rơi vào lỗ hổng điểm thấp nhưng bị lệch kỹ năng Lý thuyết / Code hoặc vướng sàn kép
   (M_th >= 60 & M_code >= 65), gắn nhãn `skill_imbalance`.
"""

from __future__ import annotations

from collections import defaultdict, deque
from typing import Any, Callable, Iterable, Optional

from sqlalchemy.orm import Session

from app.models import (
    Course,
    MasterySnapshot,
    Topic,
    TopicPrerequisite,
    utcnow,
)
from app.services.dag_validator import (
    compute_blocking_factors,
    get_ancestors,
    get_descendants,
    topological_sort,
)
from app.services.mastery_engine import (
    compute_student_topics_mastery_bulk,
    load_mastery_thresholds,
)

GAP_TYPE_LABELS: dict[str, str] = {
    "none": "Ổn định / Không có lỗ hổng",
    "root_gap": "Root Gap – Hổng kiến thức nền tiên quyết",
    "local_gap": "Local Gap – Hổng cục bộ tại chủ đề",
    "skill_imbalance": "Lệch kỹ năng Lý thuyết / Thực hành Code",
}

GAP_TYPE_BADGES: dict[str, str] = {
    "none": "bg-light text-muted border",
    "root_gap": "bg-danger text-white",
    "local_gap": "bg-warning text-dark",
    "skill_imbalance": "bg-info text-dark",
}


def _is_partial_confidence_high_performer(metrics: dict[str, Any]) -> bool:
    """
    Kiểm tra trường hợp sinh viên mới làm số lượng câu vừa qua ngưỡng 0.50 (VD: 4/4 câu đúng trong
    Diagnostic Test / Mini-Check => C = 0.5333 < 0.75) nên M = M_raw * C bị thấp chỉ do C < 0.75,
    trong khi chất lượng thực tế đạt chuẩn xuất sắc trên cả hai trục (M_raw >= 75, M_th >= 60, M_code >= 65).
    """
    c_val = float(metrics.get("confidence_c", 0.0) or 0.0)
    if c_val >= 0.75 or c_val < 0.50:
        return False
    u_th = int(metrics.get("unique_theory_count", 0) or 0)
    u_code = int(metrics.get("unique_code_count", 0) or 0)
    raw_m = float(metrics.get("raw_m", 0.0) or 0.0)
    th_m = float(metrics.get("theory_m", 0.0) or 0.0)
    cd_m = float(metrics.get("code_m", 0.0) or 0.0)
    return u_th > 0 and u_code > 0 and raw_m >= 75.0 and th_m >= 60.0 and cd_m >= 65.0


def is_topic_low_performance(
    metrics: dict[str, Any],
    effective_cutoff: float = 60.0,
    code_cutoff: float = 50.0,
) -> bool:
    """
    Kiểm tra chủ đề v có đang gặp kết quả đánh giá thấp cần kích hoạt truy vết lỗ hổng trên DAG (Mục 7.2):
        M(v) < 60 hoặc M_code(v) < 50
    - Nếu chủ đề chưa từng làm câu nào (`total_unique_items == 0`) hoặc đã `mastered`: False.
    - Nếu `C(v) < 0.50` (ít dữ liệu ban đầu): chỉ kích hoạt khi chất lượng quan sát thực sự thấp
      (`observed_m < 60` hoặc đã làm câu/bài code nhưng `code_m < 50`).
    - Nếu `0.50 <= C(v) < 0.75`: miễn trừ nhiễu giả nếu đạt `_is_partial_confidence_high_performer`.
    - Nếu `C(v) >= 0.75`: áp dụng đúng bất đẳng thức `M(v) < 60 hoặc M_code(v) < 50`.
    """
    u_th = int(metrics.get("unique_theory_count", 0) or 0)
    u_code = int(metrics.get("unique_code_count", 0) or 0)
    total_u = int(metrics.get("total_unique_items", u_th + u_code) or 0)
    if total_u <= 0 or metrics.get("mastery_status") == "mastered":
        return False

    c_val = float(metrics.get("confidence_c", 0.0) or 0.0)
    eff_m = float(metrics.get("effective_m", 0.0) or 0.0)
    code_m = float(metrics.get("code_m", 0.0) or 0.0)
    obs_m = float(metrics.get("observed_m", metrics.get("raw_m", 0.0)) or 0.0)

    if c_val < 0.50:
        return (obs_m < effective_cutoff) or (u_code > 0 and code_m < code_cutoff)

    if _is_partial_confidence_high_performer(metrics):
        return False

    return (eff_m < effective_cutoff) or (code_m < code_cutoff)


def is_ancestor_weak(
    metrics: dict[str, Any],
    min_confidence: float = 0.50,
    effective_cutoff: float = 60.0,
    code_cutoff: float = 55.0,
) -> bool:
    """
    Điều kiện một tổ tiên u thuộc tập tổ tiên yếu W(v) theo Mục 7.2(3):
        C(u) >= 0.50 AND (M(u) < 60 OR M_code(u) < 55)
    """
    c_val = float(metrics.get("confidence_c", 0.0) or 0.0)
    if c_val < min_confidence:
        return False
    if metrics.get("mastery_status") == "mastered":
        return False
    if _is_partial_confidence_high_performer(metrics):
        return False

    eff_m = float(metrics.get("effective_m", 0.0) or 0.0)
    code_m = float(metrics.get("code_m", 0.0) or 0.0)
    return (eff_m < effective_cutoff) or (code_m < code_cutoff)


def _find_shortest_prerequisite_path(
    edges: Iterable[tuple[int, int]],
    source: int,
    target: int,
) -> list[int]:
    """Tìm đường dẫn tiên quyết ngắn nhất `source -> ... -> target` để giải thích trực quan chuỗi lỗ hổng."""
    if source == target:
        return [source]
    adj: dict[int, list[int]] = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
    for u in adj:
        adj[u].sort()

    visited = {source}
    parent: dict[int, int] = {}
    queue: deque[int] = deque([source])
    while queue:
        curr = queue.popleft()
        for nxt in adj.get(curr, ()):
            if nxt not in visited:
                visited.add(nxt)
                parent[nxt] = curr
                if nxt == target:
                    path = [target]
                    step = target
                    while step in parent:
                        step = parent[step]
                        path.append(step)
                    path.reverse()
                    return path
                queue.append(nxt)
    return [source, target]


def analyze_dag_gaps(
    nodes: Iterable[int],
    edges: Iterable[tuple[int, int]],
    metrics_by_topic: dict[int, dict[str, Any]],
    priority_key: Optional[Callable[[int], Any]] = None,
    topic_labels: Optional[dict[int, str]] = None,
) -> dict[int, dict[str, Any]]:
    """
    Hàm thuần toán học phân tích lỗ hổng kiến thức cho toàn bộ đỉnh trên đồ thị DAG G = (V, E).

    Trả về dict `topic_id -> gap_report` gồm:
    - `topo_rank`: Thứ tự topo (1..|V|)
    - `blocking_factor`: Chỉ số tác động chặn B(u) = |Desc(u)| / (|V| - 1)
    - `gap_type`: 'none' | 'root_gap' | 'local_gap' | 'skill_imbalance'
    - `root_gap_topic_id`: Đỉnh tổ tiên yếu u* có thứ tự topo nhỏ nhất (nếu `gap_type == 'root_gap'`)
    - `gap_trace_path`: Chuỗi đỉnh từ u* dẫn tới v `[u*, ..., v]`
    - `weak_ancestors`: Danh sách W(v) sắp theo thứ tự topo tăng dần
    - `needs_mini_check`: True nếu tồn tại cha trực tiếp u in Pred(v) có C(u) < 0.50 khi v điểm thấp
    - `mini_check_topic_ids`: Danh sách cha trực tiếp u in Pred(v) có C(u) < 0.50
    - `is_root_gap_source`: True nếu chính chủ đề này đang là gốc gây lỗ hổng cho ít nhất 1 chủ đề hậu duệ
    - `explanation_vi`: Lời giải thích chẩn đoán tiếng Việt rõ ràng
    """
    node_list = list(dict.fromkeys(int(n) for n in nodes))
    edge_list = [(int(u), int(v)) for u, v in edges]
    for u, v in edge_list:
        if u not in node_list:
            node_list.append(u)
        if v not in node_list:
            node_list.append(v)

    if not node_list:
        return {}

    topo_order = topological_sort(node_list, edge_list, priority_key=priority_key)
    topo_rank_map = {nid: idx + 1 for idx, nid in enumerate(topo_order)}
    blocking_map = compute_blocking_factors(node_list, edge_list)

    direct_parents_map: dict[int, list[int]] = {nid: [] for nid in node_list}
    for u, v in edge_list:
        if u not in direct_parents_map[v]:
            direct_parents_map[v].append(u)
    for v in direct_parents_map:
        direct_parents_map[v].sort(key=lambda uid: topo_rank_map[uid])

    labels = topic_labels or {nid: f"Topic #{nid}" for nid in node_list}

    reports: dict[int, dict[str, Any]] = {}
    root_source_dependents: dict[int, list[int]] = defaultdict(list)

    for v in topo_order:
        m_v = metrics_by_topic.get(v, {})
        ancestors = sorted(get_ancestors(edge_list, v), key=lambda uid: topo_rank_map[uid])
        descendants = sorted(get_descendants(edge_list, v), key=lambda uid: topo_rank_map[uid])
        direct_parents = direct_parents_map[v]

        low_perf = is_topic_low_performance(m_v)
        has_imbalance = bool(m_v.get("has_skill_imbalance", False))
        imbalance_dir = m_v.get("imbalance_direction")

        weak_ancestors: list[int] = []
        mini_check_topics: list[int] = []
        unverified_ancestors: list[int] = []
        root_gap_id: Optional[int] = None
        trace_path: list[int] = []
        gap_type = "none"
        explanation = ""

        if low_perf:
            # Bước 2 (Mục 7.2): Kiểm tra cha trực tiếp u in Pred(v) chưa đủ độ tin cậy C(u) < 0.50
            for parent_id in direct_parents:
                m_parent = metrics_by_topic.get(parent_id, {})
                c_parent = float(m_parent.get("confidence_c", 0.0) or 0.0)
                if c_parent < 0.50:
                    mini_check_topics.append(parent_id)

            for anc_id in ancestors:
                m_anc = metrics_by_topic.get(anc_id, {})
                c_anc = float(m_anc.get("confidence_c", 0.0) or 0.0)
                if c_anc < 0.50:
                    unverified_ancestors.append(anc_id)
                elif is_ancestor_weak(m_anc):
                    weak_ancestors.append(anc_id)

            # Bước 3 (Mục 7.2): Nếu W(v) != empty, chọn u* có thứ tự topo nhỏ nhất làm Root Gap
            if weak_ancestors:
                root_gap_id = weak_ancestors[0]  # Đã sắp xếp tăng dần theo `topo_rank_map`
                gap_type = "root_gap"
                trace_path = _find_shortest_prerequisite_path(edge_list, root_gap_id, v)
                root_source_dependents[root_gap_id].append(v)

                root_lbl = labels.get(root_gap_id, str(root_gap_id))
                v_lbl = labels.get(v, str(v))
                chain_str = " → ".join(labels.get(nid, str(nid)) for nid in trace_path)
                m_root = metrics_by_topic.get(root_gap_id, {})
                explanation = (
                    f"Phát hiện lỗ hổng kiến thức gốc (Root Gap) tại chủ đề nền tảng '{root_lbl}' "
                    f"(M = {m_root.get('effective_m', 0.0)}%, M_code = {m_root.get('code_m', 0.0)}%) "
                    f"trên chuỗi tiên quyết [{chain_str}] ảnh hưởng trực tiếp tới '{v_lbl}'."
                )
                if mini_check_topics:
                    mc_str = ", ".join(labels.get(pid, str(pid)) for pid in mini_check_topics)
                    explanation += f" Đồng thời cần làm Mini-Check 4 câu tại [{mc_str}] do chưa đủ dữ liệu (C < 0.50)."
            else:
                gap_type = "local_gap"
                v_lbl = labels.get(v, str(v))
                if mini_check_topics:
                    mc_str = ", ".join(labels.get(pid, str(pid)) for pid in mini_check_topics)
                    explanation = (
                        f"Kết quả tại '{v_lbl}' còn thấp nhưng chủ đề tiên quyết trực tiếp [{mc_str}] "
                        f"chưa đủ dữ liệu đánh giá (C < 0.50) — hệ thống đề xuất làm bài Mini-Check 4 câu để xác minh nền tảng."
                    )
                else:
                    explanation = (
                        f"Lỗ hổng cục bộ (Local Gap) tại '{v_lbl}': các chủ đề tiên quyết phía trước đã ổn định, "
                        f"sinh viên chỉ cần tập trung củng cố trực tiếp kiến thức và bài tập của '{v_lbl}'."
                    )
        elif has_imbalance:
            gap_type = "skill_imbalance"
            v_lbl = labels.get(v, str(v))
            th_m = m_v.get("theory_m", 0.0)
            cd_m = m_v.get("code_m", 0.0)
            if imbalance_dir == "theory_strong_code_weak":
                explanation = (
                    f"Lệch kỹ năng tại '{v_lbl}': Vững Lý thuyết (M_th = {th_m}%) nhưng yếu Thực hành Code "
                    f"(M_code = {cd_m}% < sàn 65%). Cần ưu tiên làm bài tập Gõ Code để vượt sàn kép."
                )
            else:
                explanation = (
                    f"Lệch kỹ năng tại '{v_lbl}': Thực hành Code tốt (M_code = {cd_m}%) nhưng hổng Lý thuyết "
                    f"(M_th = {th_m}% < sàn 60%). Cần ôn lại bài giảng và câu hỏi khái niệm / đọc code."
                )
        else:
            status = m_v.get("mastery_status", "not_started")
            if status == "mastered":
                explanation = "Đã đạt chuẩn Thành thạo trên cả hai trục Lý thuyết, Thực hành Code và Độ tin cậy."
            elif status == "in_progress":
                if m_v.get("is_rote_capped"):
                    explanation = (
                        "Điểm bằng chứng trên bộ câu hỏi cũ đã chạm trần chiết khấu chống học vẹt (e_q <= 0.7407) "
                        "— cần làm câu hỏi / bài tập mới để chứng minh năng lực thực chất."
                    )
                else:
                    explanation = (
                        f"Đang tiến bộ tốt — cần hoàn thành thêm câu hỏi / bài gõ code độc nhất để nâng độ tin cậy "
                        f"C(t) = {m_v.get('confidence_c', 0.0)} lên >= 0.75."
                    )

        reports[v] = {
            "topic_id": v,
            "topo_rank": topo_rank_map[v],
            "blocking_factor": blocking_map.get(v, 0.0),
            "descendant_ids": descendants,
            "blocked_descendants_count": len(descendants),
            "direct_parent_ids": direct_parents,
            "ancestor_ids": ancestors,
            "is_low_performance": low_perf,
            "gap_type": gap_type,
            "gap_type_label": GAP_TYPE_LABELS[gap_type],
            "gap_type_badge": GAP_TYPE_BADGES[gap_type],
            "root_gap_topic_id": root_gap_id,
            "gap_trace_path": trace_path,
            "weak_ancestors": weak_ancestors,
            "needs_mini_check": len(mini_check_topics) > 0,
            "mini_check_topic_ids": mini_check_topics,
            "unverified_ancestors": unverified_ancestors,
            "has_skill_imbalance": has_imbalance,
            "imbalance_direction": imbalance_dir,
            "is_root_gap_source": False,
            "affected_descendant_ids": [],
            "explanation_vi": explanation,
        }

    for root_id, affected_list in root_source_dependents.items():
        if root_id in reports:
            reports[root_id]["is_root_gap_source"] = True
            reports[root_id]["affected_descendant_ids"] = affected_list

    return reports


def _collect_connected_prerequisite_subgraph(
    db: Session,
    seed_topic_ids: Iterable[int],
) -> tuple[dict[int, Topic], dict[int, Course], list[tuple[int, int]]]:
    """
    Tải toàn bộ đồ thị tiên quyết liên thông (gồm cả tổ tiên liên môn và hậu duệ)
    của tập `seed_topic_ids` để đảm bảo truy vết Root Gap và tính chỉ số chặn B(u) chính xác.
    """
    all_courses = {c.id: c for c in db.query(Course).all()}
    all_topics = {
        t.id: t
        for t in db.query(Topic).order_by(Topic.course_id.asc(), Topic.order_index.asc(), Topic.id.asc()).all()
    }
    all_edges = [(r.prerequisite_topic_id, r.topic_id) for r in db.query(TopicPrerequisite).all()]

    undirected: dict[int, set[int]] = defaultdict(set)
    for u, v in all_edges:
        undirected[u].add(v)
        undirected[v].add(u)

    relevant_ids: set[int] = set()
    queue: deque[int] = deque(tid for tid in seed_topic_ids if tid in all_topics)
    while queue:
        curr = queue.popleft()
        if curr not in relevant_ids:
            relevant_ids.add(curr)
            for nb in undirected.get(curr, ()):
                if nb not in relevant_ids and nb in all_topics:
                    queue.append(nb)

    sub_topics = {tid: all_topics[tid] for tid in relevant_ids}
    sub_edges = [(u, v) for u, v in all_edges if u in relevant_ids and v in relevant_ids]
    return sub_topics, all_courses, sub_edges


def analyze_student_course_gaps(
    db: Session,
    student_id: int,
    course_id: int,
    thresholds: Optional[dict[str, float]] = None,
) -> dict[str, Any]:
    """
    Tính toán trọn gói Hồ sơ Năng lực Kép + Chẩn đoán Lỗ hổng Kiến thức trên DAG cho một khóa học
    (tự động bao gồm cả các chủ đề tiên quyết liên môn phía trước nếu có).
    """
    course_topics = (
        db.query(Topic)
        .filter(Topic.course_id == course_id)
        .order_by(Topic.order_index.asc(), Topic.id.asc())
        .all()
    )
    course_topic_ids = [t.id for t in course_topics]
    if not course_topic_ids:
        return {
            "course_id": course_id,
            "thresholds": thresholds or load_mastery_thresholds(db),
            "topics": {},
            "all_graph_topics": {},
            "summary": {
                "total_topics": 0,
                "mastered_count": 0,
                "in_progress_count": 0,
                "weak_count": 0,
                "not_started_count": 0,
                "root_gap_count": 0,
                "local_gap_count": 0,
                "skill_imbalance_count": 0,
                "mini_check_recommendations": [],
            },
        }

    cfg = thresholds if thresholds is not None else load_mastery_thresholds(db)
    sub_topics, all_courses, sub_edges = _collect_connected_prerequisite_subgraph(db, course_topic_ids)

    mastery_map = compute_student_topics_mastery_bulk(
        db=db,
        student_id=student_id,
        topic_ids=sub_topics.keys(),
        thresholds=cfg,
    )

    topic_labels: dict[int, str] = {}
    for tid, t in sub_topics.items():
        c_obj = all_courses.get(t.course_id)
        prefix = f"{c_obj.code}:{t.code}" if (c_obj and t.course_id != course_id) else t.code
        topic_labels[tid] = f"{prefix} ({t.title})"

    gap_reports = analyze_dag_gaps(
        nodes=sub_topics.keys(),
        edges=sub_edges,
        metrics_by_topic=mastery_map,
        priority_key=lambda tid: (sub_topics[tid].course_id, sub_topics[tid].order_index, tid),
        topic_labels=topic_labels,
    )

    enriched_all: dict[int, dict[str, Any]] = {}
    for tid, t in sub_topics.items():
        c_obj = all_courses.get(t.course_id)
        m_info = mastery_map[tid]
        g_info = gap_reports[tid]

        root_topic_obj = sub_topics.get(g_info["root_gap_topic_id"]) if g_info["root_gap_topic_id"] else None
        root_course_obj = all_courses.get(root_topic_obj.course_id) if root_topic_obj else None

        mini_check_targets = []
        for mc_tid in g_info["mini_check_topic_ids"]:
            mc_t = sub_topics.get(mc_tid)
            if mc_t:
                mc_c = all_courses.get(mc_t.course_id)
                mini_check_targets.append(
                    {
                        "topic_id": mc_t.id,
                        "course_id": mc_t.course_id,
                        "course_code": mc_c.code if mc_c else "",
                        "code": mc_t.code,
                        "title": mc_t.title,
                        "is_external": mc_t.course_id != course_id,
                    }
                )

        enriched_all[tid] = {
            "topic": t,
            "course_code": c_obj.code if c_obj else "",
            "mastery": m_info,
            "gap": g_info,
            "root_gap_topic": (
                {
                    "topic_id": root_topic_obj.id,
                    "course_id": root_topic_obj.course_id,
                    "course_code": root_course_obj.code if root_course_obj else "",
                    "code": root_topic_obj.code,
                    "title": root_topic_obj.title,
                    "is_external": root_topic_obj.course_id != course_id,
                    "effective_m": mastery_map[root_topic_obj.id]["effective_m"],
                    "code_m": mastery_map[root_topic_obj.id]["code_m"],
                }
                if root_topic_obj
                else None
            ),
            "mini_check_targets": mini_check_targets,
        }

    course_profiles = {tid: enriched_all[tid] for tid in course_topic_ids if tid in enriched_all}

    mastered_cnt = sum(1 for p in course_profiles.values() if p["mastery"]["mastery_status"] == "mastered")
    in_prog_cnt = sum(1 for p in course_profiles.values() if p["mastery"]["mastery_status"] == "in_progress")
    weak_cnt = sum(1 for p in course_profiles.values() if p["mastery"]["mastery_status"] == "weak")
    not_started_cnt = sum(1 for p in course_profiles.values() if p["mastery"]["mastery_status"] == "not_started")

    root_gap_cnt = sum(1 for p in course_profiles.values() if p["gap"]["gap_type"] == "root_gap")
    local_gap_cnt = sum(1 for p in course_profiles.values() if p["gap"]["gap_type"] == "local_gap")
    imbalance_cnt = sum(1 for p in course_profiles.values() if p["gap"]["gap_type"] == "skill_imbalance")

    seen_mc: set[int] = set()
    mini_check_recs: list[dict[str, Any]] = []
    for p in sorted(course_profiles.values(), key=lambda x: x["gap"]["topo_rank"]):
        for mc in p["mini_check_targets"]:
            if mc["topic_id"] not in seen_mc:
                seen_mc.add(mc["topic_id"])
                mini_check_recs.append(mc)

    return {
        "course_id": course_id,
        "thresholds": cfg,
        "topics": course_profiles,
        "all_graph_topics": enriched_all,
        "summary": {
            "total_topics": len(course_profiles),
            "mastered_count": mastered_cnt,
            "in_progress_count": in_prog_cnt,
            "weak_count": weak_cnt,
            "not_started_count": not_started_cnt,
            "root_gap_count": root_gap_cnt,
            "local_gap_count": local_gap_cnt,
            "skill_imbalance_count": imbalance_cnt,
            "mini_check_recommendations": mini_check_recs,
        },
    }


def record_mastery_snapshots_for_topics(
    db: Session,
    student_id: int,
    target_topic_ids: Iterable[int],
    attempt_id: Optional[int] = None,
) -> list[MasterySnapshot]:
    """
    Tính lại năng lực kép + chẩn đoán lỗ hổng DAG trên toàn bộ thành phần liên thông của `target_topic_ids`,
    lưu bản chụp lịch sử mới vào `mastery_snapshots` cho các chủ đề vừa làm bài (`target_topic_ids`),
    đồng thời cập nhật bản chụp cho các chủ đề hậu duệ đã từng làm bài nếu `gap_type` của chúng thay đổi
    (ví dụ: sau khi sinh viên lấp xong Root Gap ở T1 thì T2 tự động chuyển từ `root_gap` về `local_gap`).
    """
    seed_ids = list(dict.fromkeys(int(tid) for tid in target_topic_ids))
    if not seed_ids:
        return []

    cfg = load_mastery_thresholds(db)
    sub_topics, all_courses, sub_edges = _collect_connected_prerequisite_subgraph(db, seed_ids)
    if not sub_topics:
        return []

    mastery_map = compute_student_topics_mastery_bulk(
        db=db,
        student_id=student_id,
        topic_ids=sub_topics.keys(),
        thresholds=cfg,
    )

    topic_labels = {
        tid: f"{all_courses[t.course_id].code}:{t.code}" if t.course_id in all_courses else t.code
        for tid, t in sub_topics.items()
    }
    gap_reports = analyze_dag_gaps(
        nodes=sub_topics.keys(),
        edges=sub_edges,
        metrics_by_topic=mastery_map,
        priority_key=lambda tid: (sub_topics[tid].course_id, sub_topics[tid].order_index, tid),
        topic_labels=topic_labels,
    )

    # Tìm bản chụp gần nhất của các đỉnh khác trong thành phần liên thông để đồng bộ nếu gap_type đổi
    latest_existing: dict[int, MasterySnapshot] = {}
    existing_rows = (
        db.query(MasterySnapshot)
        .filter(
            MasterySnapshot.student_id == student_id,
            MasterySnapshot.topic_id.in_(list(sub_topics.keys())),
        )
        .order_by(MasterySnapshot.recorded_at.asc(), MasterySnapshot.id.asc())
        .all()
    )
    for snap in existing_rows:
        latest_existing[snap.topic_id] = snap

    topics_to_record: list[int] = [tid for tid in seed_ids if tid in sub_topics]
    for tid in sub_topics:
        if tid in topics_to_record:
            continue
        prev_snap = latest_existing.get(tid)
        if prev_snap is not None:
            new_gap = gap_reports[tid]["gap_type"]
            new_status = mastery_map[tid]["mastery_status"]
            if prev_snap.gap_type != new_gap or prev_snap.mastery_status != new_status:
                topics_to_record.append(tid)

    now = utcnow()
    created_snapshots: list[MasterySnapshot] = []
    for tid in topics_to_record:
        m = mastery_map[tid]
        g = gap_reports[tid]
        snap = MasterySnapshot(
            student_id=student_id,
            topic_id=tid,
            attempt_id=attempt_id if tid in seed_ids else None,
            progress_p=m["progress_p"],
            theory_m=m["theory_m"],
            code_m=m["code_m"],
            confidence_c=m["confidence_c"],
            raw_m=m["raw_m"],
            effective_m=m["effective_m"],
            mastery_status=m["mastery_status"],
            gap_type=g["gap_type"],
            dominant_error_type=m["dominant_error_type"],
            recorded_at=now,
        )
        db.add(snap)
        created_snapshots.append(snap)

    db.commit()
    for snap in created_snapshots:
        db.refresh(snap)

    return created_snapshots
