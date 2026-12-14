"""Модуль для чтения и валидации INI-конфигурации."""

import configparser
import os
from dataclasses import dataclass

MIN_DEPTH = 1


@dataclass
class AppConfig:
    """Структура параметров конфигурации приложения."""

    package_name: str
    repo_url: str
    test_mode: bool
    package_version: str
    output_file: str
    max_depth: int
    filter_substring: str


def _parse_bool(value: str) -> bool:
    """Преобразует строковое значение в булево."""
    val = value.strip().lower()
    if val in ("true", "1", "yes"):
        return True
    if val in ("false", "0", "no"):
        return False
    raise ValueError(f"Некорректное булево значение: {value}")


def load_config(filepath: str) -> AppConfig:
    """Читает и проверяет параметры из INI-файла."""
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"Файл конфигурации не найден: {filepath}")

    parser = configparser.ConfigParser()
    parser.read(filepath, encoding="utf-8")

    if "settings" not in parser:
        raise ValueError("Отсутствует секция [settings] в конфигурации.")

    sec = parser["settings"]
    pkg_name = sec.get("package_name", "").strip()
    if not pkg_name:
        raise ValueError("Параметр package_name не может быть пустым.")

    repo_url = sec.get("repo_url", "").strip()
    if not repo_url:
        raise ValueError("Параметр repo_url не может быть пустым.")

    test_mode = _parse_bool(sec.get("test_mode", "false"))
    pkg_ver = sec.get("package_version", "").strip()
    out_file = sec.get("output_file", "graph.png").strip()
    if not out_file:
        raise ValueError("Параметр output_file не может быть пустым.")

    try:
        max_depth = int(sec.get("max_depth", "1"))
    except ValueError as err:
        raise ValueError("max_depth должен быть целым числом.") from err

    if max_depth < MIN_DEPTH:
        raise ValueError(f"max_depth должен быть >= {MIN_DEPTH}.")

    filter_sub = sec.get("filter_substring", "").strip()

    return AppConfig(
        package_name=pkg_name,
        repo_url=repo_url,
        test_mode=test_mode,
        package_version=pkg_ver,
        output_file=out_file,
        max_depth=max_depth,
        filter_substring=filter_sub,
    )
