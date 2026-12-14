"""Главный модуль CLI-инструмента визуализации зависимостей."""

import sys
from typing import Dict, List

from apt_fetcher import fetch_apt_index, parse_apt_packages, parse_test_repo
from config_parser import AppConfig, load_config
from graph_builder import build_graph_recursive_bfs, get_load_order
from visualizer import generate_dot, save_graph_png

EXPECTED_ARGS = 2


def _get_adjacency_list(cfg: AppConfig) -> Dict[str, List[str]]:
    """Загружает граф зависимостей из тестового файла или репозитория apt."""
    if cfg.test_mode:
        return parse_test_repo(cfg.repo_url)

    raw_index = fetch_apt_index(cfg.repo_url)
    parsed = parse_apt_packages(raw_index)

    if cfg.package_name not in parsed:
        raise ValueError(f"Пакет {cfg.package_name} не найден в репозитории.")

    versions = parsed[cfg.package_name]
    if cfg.package_version and cfg.package_version not in versions:
        raise ValueError(
            f"Версия {cfg.package_version} не найдена для {cfg.package_name}."
        )

    adj_list: Dict[str, List[str]] = {}
    for pkg, ver_map in parsed.items():
        if pkg == cfg.package_name and cfg.package_version:
            adj_list[pkg] = ver_map[cfg.package_version]
        else:
            latest_ver = next(iter(ver_map))
            adj_list[pkg] = ver_map[latest_ver]
    return adj_list


def run_cli(config_path: str) -> None:
    """Выполняет полный цикл анализа и визуализации зависимостей."""
    cfg = load_config(config_path)
    adj_list = _get_adjacency_list(cfg)
    graph = build_graph_recursive_bfs(
        adj_list, cfg.package_name, cfg.max_depth, cfg.filter_substring
    )
    load_order = get_load_order(graph, cfg.package_name)
    print("Порядок загрузки зависимостей:", " -> ".join(load_order))

    dot_code = generate_dot(graph)
    print("\nGraphviz DOT:\n" + dot_code)
    save_graph_png(dot_code, cfg.output_file)
    print(f"\nГраф сохранен в файл: {cfg.output_file}")


if __name__ == "__main__":
    if len(sys.argv) != EXPECTED_ARGS:
        print("Использование: python3 src/main.py <путь_к_config.ini>")
        sys.exit(1)
    try:
        run_cli(sys.argv[1])
    except Exception as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        sys.exit(1)
