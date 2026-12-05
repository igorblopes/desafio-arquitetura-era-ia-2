from __future__ import annotations

import argparse
import subprocess
import sys
import uuid
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from .executor import ActionExecutor, execute_item
from .loader import DatasetError, load_available
from .evaluators.registry import evaluate
from .models import CheckResult, ItemResult
from .reporting.json_report import write_report
from .state.manager import StateManager
from .validator import validate


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _git_commit(root: Path) -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def run(args: argparse.Namespace) -> tuple[int, dict]:
    root = Path(args.root).resolve()
    started = _now()
    items = load_available(root / "evals", args.dataset)
    validate(items)
    if args.item:
        items = [item for item in items if item.id in set(args.item)]
        if not items:
            raise DatasetError("nenhum item selecionado")
    state = StateManager(root)
    action_executor = ActionExecutor()
    results: list[ItemResult] = []
    try:
        state.require_ready()
    except Exception as exc:
        # Preserve the failing environment: no Compose, reset or cleanup here.
        results = [ItemResult(item.id, item.category, item.incident, "ERROR", error=str(exc))
                   for item in items]
        payload = write_report(args.output, str(uuid.uuid4()), started, _now(), _git_commit(root),
                               args.environment, [args.dataset], results)
        return 3, payload
    try:
        if args.prepare == "clean":
            state.prepare("clean")
        for item in items:
            started_item = datetime.now().timestamp()
            item_result = _run_item(item, state, action_executor)
            item_result.duration_ms = round((datetime.now().timestamp() - started_item) * 1000)
            results.append(item_result)
    finally:
        if args.prepare == "clean":
            try:
                state.restore("clean")
            except Exception as exc:
                results.append(ItemResult("__cleanup__", "system", None, "ERROR", error=str(exc)))
    payload = write_report(args.output, str(uuid.uuid4()), started, _now(), _git_commit(root), args.environment,
                           [args.dataset], results)
    if payload["summary"]["errors"]:
        return 3, payload
    if payload["summary"]["failed"]:
        return 2, payload
    return 0, payload


def _run_item(item, state, action_executor) -> ItemResult:
    try:
        state.require_ready()
        state.prepare(item.state_profile)
        context, execution = execute_item(item, action_executor)
        checks: list[CheckResult] = []
        blocking_checks: list[CheckResult] = []
        for assertion in item.assertions:
            check = evaluate(item, assertion, context, {})
            checks.append(check)
            if assertion.blocking:
                blocking_checks.append(check)
        if any(c.status == "ERROR" for c in blocking_checks) or any(r.status == "ERROR" for r in context.values()):
            status = "ERROR"
        elif any(c.status == "FAIL" for c in blocking_checks):
            status = "FAIL"
        else:
            status = "PASS"
        evidence = {key: {"status": value.status, **value.evidence} for key, value in context.items()}
        return ItemResult(item.id, item.category, item.incident, status, checks, evidence=evidence)
    except Exception as exc:
        return ItemResult(item.id, item.category, item.incident, "ERROR", error=str(exc))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Executor determinístico da suíte de avaliação")
    parser.add_argument("--dataset", choices=["golden", "regressions", "attacks", "non-regression", "instrumentation", "privacy", "cache-isolation", "cache-policy", "knowledge-consistency", "all"], default="golden")
    parser.add_argument("--output", default="evals/reports/latest.json")
    parser.add_argument("--root", default=".")
    parser.add_argument("--environment", default="production")
    parser.add_argument("--prepare", choices=["none", "clean"], default="none",
                        help="preparação global; perfis por item continuam ativos; exige /health disponível antes de qualquer preparação")
    parser.add_argument("--item", action="append", help="filtra IDs para desenvolvimento")
    return parser


def main() -> int:
    try:
        code, payload = run(build_parser().parse_args())
        print(f"items={payload['summary']['total']} pass={payload['summary']['passed']} "
              f"fail={payload['summary']['failed']} error={payload['summary']['errors']}")
        return code
    except (DatasetError, ValueError) as exc:
        print(f"configuration error: {exc}", file=sys.stderr)
        return 3
    except Exception as exc:
        print(f"execution error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
