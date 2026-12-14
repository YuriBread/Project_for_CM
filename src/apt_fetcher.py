"""Модуль для получения зависимостей пакетов Ubuntu (apt) и тестов."""

import gzip
import os
import re
import urllib.request
from typing import Dict, List


def fetch_apt_index(url: str) -> str:
    """Загружает и распаковывает индекс пакетов Ubuntu."""
    req = urllib.request.urlopen(url, timeout=15)
    raw_data = req.read()
    if url.endswith(".gz"):
        return gzip.decompress(raw_data).decode("utf-8", errors="replace")
    return raw_data.decode("utf-8", errors="replace")


def _clean_dep_name(dep_token: str) -> str:
    """Извлекает чистое имя пакета без версий и альтернатив."""
    first_alt = dep_token.split("|")[0].strip()
    match = re.match(r"^([a-zA-Z0-9.+-]+)", first_alt)
    return match.group(1) if match else ""


def parse_apt_packages(raw_text: str) -> Dict[str, Dict[str, List[str]]]:
    """Парсит текст индекса Packages в словарь {пакет: {версия: [завис.]}}."""
    repo: Dict[str, Dict[str, List[str]]] = {}
    blocks = raw_text.strip().split("\n\n")

    for block in blocks:
        pkg, ver, deps = "", "", []
        for line in block.splitlines():
            if line.startswith("Package: "):
                pkg = line[len("Package: "):].strip()
            elif line.startswith("Version: "):
                ver = line[len("Version: "):].strip()
            elif line.startswith("Depends: "):
                raw_deps = line[len("Depends: "):].split(",")
                deps = [_clean_dep_name(d) for d in raw_deps if d.strip()]
                deps = [d for d in deps if d]
        if pkg and ver:
            repo.setdefault(pkg, {})[ver] = deps
    return repo


def parse_test_repo(filepath: str) -> Dict[str, List[str]]:
    """Читает тестовый репозиторий из текстового файла."""
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"Тестовый файл не найден: {filepath}")

    graph: Dict[str, List[str]] = {}
    with open(filepath, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or ":" not in line:
                continue
            pkg, raw_deps = line.split(":", 1)
            deps = [d.strip() for d in raw_deps.split(",") if d.strip()]
            graph[pkg.strip()] = deps
    return graph
