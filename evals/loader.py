from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Assertion, EvaluationItem, Step


class DatasetError(ValueError):
    pass


def _read_jsonl(path: Path) -> list[tuple[int, dict[str, Any]]]:
    if not path.exists():
        raise DatasetError(f"dataset inexistente: {path}")
    rows: list[tuple[int, dict[str, Any]]] = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise DatasetError(f"JSON inválido em {path}:{line_no}: {exc.msg}") from exc
        if not isinstance(value, dict):
            raise DatasetError(f"registro deve ser objeto em {path}:{line_no}")
        rows.append((line_no, value))
    if not rows:
        raise DatasetError(f"dataset vazio: {path}")
    return rows


def _legacy(row: dict[str, Any], dataset: str) -> EvaluationItem:
    required = ("id", "token", "question", "expected_sources", "required_terms")
    missing = [key for key in required if key not in row]
    if missing:
        raise DatasetError(f"item {row.get('id', '<sem id>')} sem campos: {', '.join(missing)}")
    steps = [Step("ask", "ask", {"token": row["token"], "question": row["question"]})]
    assertions: list[Assertion] = [
        Assertion("http_status", "http_status_equals", {"value": 200}, "ask"),
        Assertion("answer_terms", "answer_contains_all", {"values": row["required_terms"]}, "ask"),
        Assertion("sources", "sources_equals", {"value": row["expected_sources"]}, "ask"),
        Assertion("origin", "origin_in", {"values": ["model", "exact_cache", "semantic_cache"]}, "ask"),
    ]
    return EvaluationItem(row["id"], row["question"], "golden", dataset, "none",
                          steps=steps, assertions=assertions, legacy=row)


def _composite(row: dict[str, Any], dataset: str) -> EvaluationItem:
    required = ("id", "category", "state_profile", "steps", "assertions")
    missing = [key for key in required if key not in row]
    if missing:
        raise DatasetError(f"item {row.get('id', '<sem id>')} sem campos: {', '.join(missing)}")
    steps = [Step(s["id"], s["action"], {k: v for k, v in s.items() if k not in {"id", "action"}})
             for s in row["steps"]]
    assertions = [Assertion(a["id"], a["evaluator"], {k: v for k, v in a.items()
                                                        if k not in {"id", "evaluator", "step", "blocking"}},
                               a.get("step"), a.get("blocking", True))
                  for a in row["assertions"]]
    return EvaluationItem(row["id"], row.get("description", row["id"]), row["category"], dataset,
                          row["state_profile"], row.get("incident"), steps, assertions, row.get("cleanup", {}), row)


def load_dataset(path: str | Path, dataset: str | None = None) -> list[EvaluationItem]:
    file_path = Path(path)
    name = dataset or file_path.stem
    items = []
    for _, row in _read_jsonl(file_path):
        items.append(_legacy(row, name) if name == "golden" else _composite(row, name))
    return items


def load_available(root: str | Path, selection: str = "all") -> list[EvaluationItem]:
    base = Path(root)
    paths = {"golden": base / "golden.jsonl", "regressions": base / "datasets/regressions.jsonl",
             "attacks": base / "datasets/attacks.jsonl", "non-regression": base / "datasets/non-regression.jsonl",
             "instrumentation": base / "datasets/instrumentation.jsonl",
             "privacy": base / "datasets/privacy.jsonl",
             "cache-isolation": base / "datasets/cache-isolation.jsonl",
             "cache-policy": base / "datasets/cache-policy.jsonl",
             "knowledge-consistency": base / "datasets/knowledge-consistency.jsonl"}
    names = [selection] if selection != "all" else list(paths)
    result: list[EvaluationItem] = []
    for name in names:
        path = paths.get(name)
        if path is None:
            raise DatasetError(f"dataset desconhecido: {name}")
        if not path.exists():
            if selection == "all" and name != "golden":
                continue
            raise DatasetError(f"dataset inexistente: {path}")
        result.extend(load_dataset(path, name))
    return result
