"""Модуль построения графа зависимостей рекурсивным BFS."""

from typing import Dict, List, Set

START_DEPTH = 0


def _is_filtered(pkg: str, substring: str) -> bool:
    """Проверяет, нужно ли исключить пакет по подстроке."""
    return bool(substring) and (substring in pkg)


def build_graph_recursive_bfs(
    adj_list: Dict[str, List[str]],
    start_pkg: str,
    max_depth: int,
    filter_sub: str,
) -> Dict[str, List[str]]:
    """Строит граф зависимостей алгоритмом BFS с рекурсией."""
    if _is_filtered(start_pkg, filter_sub):
        return {}

    graph: Dict[str, List[str]] = {}
    visited: Set[str] = {start_pkg}

    def _bfs_level(current_level: List[str], depth: int) -> None:
        if not current_level or depth >= max_depth:
            return
        next_level: List[str] = []
        for pkg in current_level:
            deps = adj_list.get(pkg, [])
            valid_deps = [
                d for d in deps if not _is_filtered(d, filter_sub)
            ]
            graph[pkg] = valid_deps
            for dep in valid_deps:
                if dep not in visited:
                    visited.add(dep)
                    next_level.append(dep)
        _bfs_level(next_level, depth + 1)

    _bfs_level([start_pkg], START_DEPTH)
    for node in visited:
        graph.setdefault(node, [])
    return graph


def get_load_order(
    graph: Dict[str, List[str]], start_pkg: str
) -> List[str]:
    """Вычисляет порядок загрузки зависимостей (сначала глубокие)."""
    order: List[str] = []
    visited: Set[str] = set()
    visiting: Set[str] = set()

    def _visit(node: str) -> None:
        if node in visited or node in visiting:
            return
        visiting.add(node)
        for dep in graph.get(node, []):
            _visit(dep)
        visiting.remove(node)
        visited.add(node)
        order.append(node)

    if start_pkg in graph:
        _visit(start_pkg)
    return order
