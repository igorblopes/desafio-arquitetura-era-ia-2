from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from ..evaluators.registry import redact
from ..models import ItemResult


def write_report(path: str | Path, run_id: str, started_at: str, finished_at: str,
                 git_commit: str, environment: str, datasets: list[str], results: list[ItemResult]) -> dict[str, Any]:
    summary = {"total": len(results), "passed": sum(r.status == "PASS" for r in results),
               "failed": sum(r.status == "FAIL" for r in results), "errors": sum(r.status == "ERROR" for r in results)}
    payload = {"schema_version": "1.0", "run_id": run_id, "started_at": started_at,
               "finished_at": finished_at, "git_commit": git_commit, "environment": environment,
               "datasets": datasets, "summary": summary,
               "results": [redact(asdict(result)) for result in results]}
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload
