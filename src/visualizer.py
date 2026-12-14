"""Модуль визуализации графа зависимостей через онлайн-рендерер Graphviz."""

import urllib.parse
import urllib.request
from typing import Dict, List

RENDER_API = "https://quickchart.io"

def generate_dot(graph: Dict[str, List[str]]) -> str:
    """Формирует текстовое представление графа на языке Graphviz DOT."""
    lines = ["digraph Dependencies {", '  rankdir="TB";', "  node [shape=box];"]
    for pkg, deps in graph.items():
        if not deps:
            lines.append(f'  "{pkg}";')
        for dep in deps:
            lines.append(f'  "{pkg}" -> "{dep}";')
    lines.append("}")
    return "\n".join(lines)

def save_graph_png(dot_content: str, output_png: str) -> None:
    """Сохраняет DOT-описание в PNG через веб-сервис без установки утилит."""
    dot_file = f"{output_png}.dot"
    with open(dot_file, "w", encoding="utf-8") as file:
        file.write(dot_content)

    query = urllib.parse.urlencode({"graph": dot_content, "format": "png"})
    url = f"{RENDER_API}?{query}"
    urllib.request.urlretrieve(url, output_png)
