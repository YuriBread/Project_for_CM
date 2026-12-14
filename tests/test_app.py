"""Модульные тесты для анализатора зависимостей."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src"))
)

from graph_builder import build_graph_recursive_bfs, get_load_order
from visualizer import generate_dot


class TestDependencyGraph(unittest.TestCase):
    """Тесты построения графа, фильтрации и циклов."""

    def setUp(self) -> None:
        self.sample_repo = {
            "A": ["B", "C"],
            "B": ["D", "E"],
            "C": ["E", "F"],
            "D": ["A"],
            "E": [],
            "F": ["G"],
            "G": [],
        }

    def test_bfs_with_cycles_and_depth(self) -> None:
        """Проверка обхода с циклом (D -> A) и ограничением глубины."""
        graph = build_graph_recursive_bfs(self.sample_repo, "A", 2, "")
        self.assertIn("D", graph)
        self.assertNotIn("G", graph)

    def test_filter_substring(self) -> None:
        """Проверка исключения пакетов по подстроке."""
        graph = build_graph_recursive_bfs(self.sample_repo, "A", 5, "C")
        self.assertNotIn("C", graph)
        self.assertNotIn("F", graph)

    def test_load_order(self) -> None:
        """Проверка порядка загрузки зависимостей."""
        graph = build_graph_recursive_bfs(self.sample_repo, "A", 5, "")
        order = get_load_order(graph, "A")
        self.assertEqual(order[-1], "A")
        self.assertLess(order.index("E"), order.index("B"))

    def test_dot_generation(self) -> None:
        """Проверка генерации синтаксиса Graphviz."""
        dot = generate_dot({"A": ["B"], "B": []})
        self.assertIn('"A" -> "B";', dot)


if __name__ == "__main__":
    unittest.main()
