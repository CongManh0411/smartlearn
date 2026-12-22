"""
Bộ kiểm tra và phân tích Đồ thị Chủ đề Tiên quyết có hướng không chu trình (DAG).

Quy ước chiều cạnh tiên quyết xuyên suốt SmartLearn:
- Mỗi cạnh là cặp (prerequisite_topic_id, topic_id) = (u, v)
- Ý nghĩa: Chủ đề `u` là kiến thức tiên quyết phải nắm trước khi học chủ đề `v` (u -> v).
"""

from __future__ import annotations

import heapq
from collections import defaultdict, deque
from typing import Any, Callable, Iterable, Optional


class DAGCycleError(ValueError):
    """Ngoại lệ ném ra khi phát hiện chu trình trên đồ thị chủ đề tiên quyết."""

    def __init__(self, cycle_path: list[int], message: Optional[str] = None):
        self.cycle_path = cycle_path
        default_msg = "Phát hiện chu trình trên đồ thị tiên quyết: " + " -> ".join(str(n) for n in cycle_path)
        super().__init__(message or default_msg)


def find_cycle_dfs(
    nodes: Iterable[int],
    edges: Iterable[tuple[int, int]],
) -> Optional[list[int]]:
    """
    Phát hiện chu trình bằng thuật toán DFS 3 màu (0: chưa thăm, 1: đang trên ngăn xếp đệ quy, 2: đã hoàn tất).
    Trả về danh sách các đỉnh tạo thành chu trình [u, ..., u] nếu tồn tại, ngược lại trả về None.
    """
    node_set: set[int] = set(nodes)
    adj: dict[int, list[int]] = defaultdict(list)

    for u, v in edges:
        node_set.add(u)
        node_set.add(v)
        if u == v:
            return [u, u]
        adj[u].append(v)

    for u in adj:
        adj[u].sort()

    state: dict[int, int] = {n: 0 for n in node_set}
    parent: dict[int, int] = {}

    def dfs(u: int) -> Optional[list[int]]:
        state[u] = 1
        for v in adj.get(u, ()):
            if state[v] == 1:
                # Truy vết ngược lại chu trình từ u về v
                cycle = [v, u]
                cur = u
                while cur != v and cur in parent:
                    cur = parent[cur]
                    cycle.append(cur)
                cycle.reverse()
                return cycle
            if state[v] == 0:
                parent[v] = u
                found = dfs(v)
                if found is not None:
                    return found
        state[u] = 2
        return None

    for node in sorted(node_set):
        if state[node] == 0:
            cycle = dfs(node)
            if cycle is not None:
                return cycle

    return None


def validate_dag(
    nodes: Iterable[int],
    edges: Iterable[tuple[int, int]],
    label_lookup: Optional[dict[int, str]] = None,
) -> tuple[bool, Optional[list[int]], Optional[str]]:
    """
    Kiểm tra toàn bộ đồ thị (nodes, edges) có phải là DAG hợp lệ không.
    Trả về (is_valid, cycle_path, error_message).
    """
    cycle = find_cycle_dfs(nodes, edges)
    if cycle is None:
        return True, None, None

    if label_lookup:
        pretty_path = " → ".join(label_lookup.get(n, str(n)) for n in cycle)
    else:
        pretty_path = " → ".join(str(n) for n in cycle)

    if len(cycle) == 2 and cycle[0] == cycle[1]:
        msg = f"Chủ đề không thể tự làm tiên quyết cho chính nó ({pretty_path})."
    else:
        msg = f"Không thể tạo quan hệ tiên quyết vì gây ra chu trình: {pretty_path}."
    return False, cycle, msg


def validate_edge_addition(
    existing_edges: Iterable[tuple[int, int]],
    prerequisite_topic_id: int,
    topic_id: int,
    nodes: Optional[Iterable[int]] = None,
    label_lookup: Optional[dict[int, str]] = None,
) -> tuple[bool, Optional[list[int]], Optional[str]]:
    """
    Kiểm tra việc thêm cạnh mới (prerequisite_topic_id -> topic_id) vào đồ thị hiện có.
    Trả về (is_valid, cycle_path, error_message).
    """
    edge_list = list(existing_edges)

    if prerequisite_topic_id == topic_id:
        label = label_lookup.get(topic_id, str(topic_id)) if label_lookup else str(topic_id)
        return (
            False,
            [topic_id, topic_id],
            f"Chủ đề '{label}' không thể tự làm tiên quyết cho chính nó.",
        )

    if (prerequisite_topic_id, topic_id) in set(edge_list):
        u_lbl = label_lookup.get(prerequisite_topic_id, str(prerequisite_topic_id)) if label_lookup else str(prerequisite_topic_id)
        v_lbl = label_lookup.get(topic_id, str(topic_id)) if label_lookup else str(topic_id)
        return (
            False,
            None,
            f"Quan hệ tiên quyết '{u_lbl} → {v_lbl}' đã tồn tại.",
        )

    all_nodes: set[int] = set(nodes) if nodes is not None else set()
    for u, v in edge_list:
        all_nodes.add(u)
        all_nodes.add(v)
    all_nodes.add(prerequisite_topic_id)
    all_nodes.add(topic_id)

    simulated_edges = edge_list + [(prerequisite_topic_id, topic_id)]
    return validate_dag(all_nodes, simulated_edges, label_lookup=label_lookup)


def topological_sort(
    nodes: Iterable[int],
    edges: Iterable[tuple[int, int]],
    priority_key: Optional[Callable[[int], Any]] = None,
) -> list[int]:
    """
    Sắp xếp topo (Kahn's algorithm kết hợp hàng đợi ưu tiên để đảm bảo thứ tự tất định).
    Ném DAGCycleError nếu đồ thị chứa chu trình.
    """
    node_set: set[int] = set(nodes)
    unique_edges: set[tuple[int, int]] = set()
    for u, v in edges:
        node_set.add(u)
        node_set.add(v)
        unique_edges.add((u, v))

    key_fn = priority_key or (lambda x: x)

    adj: dict[int, list[int]] = defaultdict(list)
    in_degree: dict[int, int] = {n: 0 for n in node_set}
    for u, v in unique_edges:
        if u == v:
            raise DAGCycleError([u, u])
        adj[u].append(v)
        in_degree[v] += 1

    heap: list[tuple[Any, int]] = []
    for n in node_set:
        if in_degree[n] == 0:
            heapq.heappush(heap, (key_fn(n), n))

    order: list[int] = []
    while heap:
        _, u = heapq.heappop(heap)
        order.append(u)
        for v in adj.get(u, ()):
            in_degree[v] -= 1
            if in_degree[v] == 0:
                heapq.heappush(heap, (key_fn(v), v))

    if len(order) != len(node_set):
        cycle = find_cycle_dfs(node_set, unique_edges) or []
        raise DAGCycleError(cycle)

    return order


def get_ancestors(edges: Iterable[tuple[int, int]], topic_id: int) -> set[int]:
    """Trả về tập tất cả chủ đề tổ tiên Anc(v) (tiên quyết trực tiếp & bắc cầu) của `topic_id`."""
    rev_adj: dict[int, list[int]] = defaultdict(list)
    for u, v in edges:
        rev_adj[v].append(u)

    visited: set[int] = set()
    queue: deque[int] = deque(rev_adj.get(topic_id, ()))
    while queue:
        curr = queue.popleft()
        if curr not in visited and curr != topic_id:
            visited.add(curr)
            for parent in rev_adj.get(curr, ()):
                if parent not in visited:
                    queue.append(parent)
    return visited


def get_descendants(edges: Iterable[tuple[int, int]], topic_id: int) -> set[int]:
    """Trả về tập tất cả chủ đề hậu duệ Desc(u) phụ thuộc trực tiếp hoặc bắc cầu vào `topic_id`."""
    adj: dict[int, list[int]] = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)

    visited: set[int] = set()
    queue: deque[int] = deque(adj.get(topic_id, ()))
    while queue:
        curr = queue.popleft()
        if curr not in visited and curr != topic_id:
            visited.add(curr)
            for child in adj.get(curr, ()):
                if child not in visited:
                    queue.append(child)
    return visited


def compute_blocking_factors(
    nodes: Iterable[int],
    edges: Iterable[tuple[int, int]],
) -> dict[int, float]:
    """
    Tính chỉ số tác động chặn B(u) = |Desc(u)| / (|V| - 1) cho mọi đỉnh u thuộc V.
    (Mục 7.2 Đề xuất đề tài SmartLearn).
    """
    node_list = list(dict.fromkeys(nodes))
    edge_list = list(edges)
    for u, v in edge_list:
        if u not in node_list:
            node_list.append(u)
        if v not in node_list:
            node_list.append(v)

    total_v = len(node_list)
    if total_v <= 1:
        return {n: 0.0 for n in node_list}

    denom = total_v - 1
    return {
        u: round(len(get_descendants(edge_list, u)) / denom, 4)
        for u in node_list
    }
