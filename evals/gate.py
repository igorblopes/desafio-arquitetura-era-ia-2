"""Quality gate pareado da suíte de avaliação.

O executor mede o comportamento; este módulo decide se a versão candidata
introduziu regressões, deixou requisitos obrigatórios falharem ou produziu
evidência insuficiente para aprovação.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .loader import DatasetError, load_available
from .models import EvaluationItem
from .validator import validate

VALID_STATUSES = {"PASS", "FAIL", "ERROR"}
GATE_SCHEMA = "1.0"


class GateError(ValueError):
    """Erro de configuração, integridade ou execução do gate."""


@dataclass(frozen=True)
class Violation:
    rule: str
    evaluation_id: str | None
    baseline_status: str | None
    current_status: str | None
    message: str
    category: str | None = None
    evidence: str | None = None


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read_json(path: Path, label: str) -> dict[str, Any]:
    if not path.is_file():
        raise GateError(f"{label} inexistente: {path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise GateError(f"{label} inválido: {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise GateError(f"{label} deve ser um objeto JSON: {path}")
    return value


def _index_results(payload: dict[str, Any], label: str) -> tuple[dict[str, dict[str, Any]], list[str]]:
    results = payload.get("results")
    if not isinstance(results, list) or not results:
        raise GateError(f"{label}: results ausente ou vazio")
    index: dict[str, dict[str, Any]] = {}
    duplicates: list[str] = []
    for result in results:
        if not isinstance(result, dict) or not isinstance(result.get("id"), str) or not result["id"]:
            raise GateError(f"{label}: resultado sem identificador válido")
        result_id = result["id"]
        if result_id in index:
            duplicates.append(result_id)
        else:
            index[result_id] = result
        if result.get("status") not in VALID_STATUSES:
            raise GateError(f"{label}: status inválido para {result_id}: {result.get('status')!r}")
    if duplicates:
        raise GateError(f"{label}: IDs duplicados: {', '.join(sorted(set(duplicates)))}")
    return index, duplicates


def _validate_report(payload: dict[str, Any], label: str, expected_run_id: str | None = None) -> dict[str, dict[str, Any]]:
    if payload.get("schema_version") != GATE_SCHEMA:
        raise GateError(f"{label}: schema_version incompatível")
    if not isinstance(payload.get("run_id"), str) or not payload["run_id"]:
        raise GateError(f"{label}: run_id ausente")
    if expected_run_id and payload["run_id"] != expected_run_id:
        raise GateError(f"{label}: run_id não corresponde à execução atual")
    index, _ = _index_results(payload, label)
    summary = payload.get("summary")
    if not isinstance(summary, dict):
        raise GateError(f"{label}: summary ausente")
    counts = {status: sum(result["status"] == status for result in index.values()) for status in VALID_STATUSES}
    expected = {"total": len(index), "passed": counts["PASS"], "failed": counts["FAIL"], "errors": counts["ERROR"]}
    if any(summary.get(key) != value for key, value in expected.items()):
        raise GateError(f"{label}: summary inconsistente; esperado {expected}, observado {summary}")
    return index


def _inventory(items: list[EvaluationItem]) -> dict[str, EvaluationItem]:
    try:
        validate(items)
    except DatasetError as exc:
        raise GateError(f"inventário inválido: {exc}") from exc
    return {item.id: item for item in items}


def _metadata(result: dict[str, Any], inventory: dict[str, EvaluationItem], fallback: dict[str, Any] | None = None) -> dict[str, Any]:
    item = inventory.get(result["id"])
    if item:
        return {"category": item.category, "incident": item.incident, "source_dataset": item.source_dataset}
    return {"category": result.get("category", fallback.get("category") if fallback else None),
            "incident": result.get("incident", fallback.get("incident") if fallback else None),
            "source_dataset": None}


def _violation(rule: str, result_id: str | None, baseline: dict[str, Any] | None,
               current: dict[str, Any] | None, message: str, metadata: dict[str, Any] | None = None) -> Violation:
    details = []
    if current:
        if current.get("error"):
            details.append(str(current["error"]))
        for check in current.get("checks", []):
            if check.get("status") in {"FAIL", "ERROR"}:
                details.append(f"{check.get('id')}: {check.get('reason')}; "
                               f"esperado={json.dumps(check.get('expected'), ensure_ascii=False)}; "
                               f"observado={json.dumps(check.get('actual'), ensure_ascii=False)}")
    if details:
        message += ": " + "; ".join(details)
    return Violation(rule, result_id, baseline.get("status") if baseline else None,
                     current.get("status") if current else None, message,
                     metadata.get("category") if metadata else None)


def compare_reports(baseline: dict[str, Any], current: dict[str, Any], inventory: dict[str, EvaluationItem],
                    expected_commit: str | None = None) -> dict[str, Any]:
    baseline_by_id = _validate_report(baseline, "baseline")
    current_by_id = _validate_report(current, "relatório atual")
    if expected_commit and current.get("git_commit") != expected_commit:
        raise GateError("relatório atual não corresponde ao commit candidato")

    expected_ids = set(inventory)
    baseline_ids = set(baseline_by_id)
    current_ids = set(current_by_id)
    violations: list[Violation] = []
    non_blocking: list[dict[str, Any]] = []
    paired: list[dict[str, Any]] = []

    for result_id in sorted(baseline_ids | current_ids | expected_ids):
        old = baseline_by_id.get(result_id)
        new = current_by_id.get(result_id)
        metadata = _metadata(new or old or {"id": result_id}, inventory, old)
        old_status = old.get("status") if old else None
        new_status = new.get("status") if new else None
        if old_status and new_status:
            transition = f"{old_status} -> {new_status}"
        elif old_status:
            transition = f"{old_status} -> MISSING"
        else:
            transition = f"NEW -> {new_status or 'MISSING'}"
        rules: list[str] = []

        if old and not new:
            rules.append("HISTORICAL_ITEM_MISSING")
            violations.append(_violation("HISTORICAL_ITEM_MISSING", result_id, old, None,
                                         "item presente na baseline não apareceu no relatório atual", metadata))
        if result_id in expected_ids and not new:
            rules.append("EXPECTED_ITEM_MISSING")
            violations.append(_violation("EXPECTED_ITEM_MISSING", result_id, old, None,
                                         "item esperado pelo inventário não foi executado", metadata))
        if new and new_status == "ERROR":
            rules.append("EVALUATION_ERROR")
            violations.append(_violation("EVALUATION_ERROR", result_id, old, new,
                                         "avaliação terminou com ERROR", metadata))
        if old_status == "PASS" and new_status == "FAIL":
            rules.append("REGRESSION_FROM_BASELINE")
            violations.append(_violation("REGRESSION_FROM_BASELINE", result_id, old, new,
                                         "item historicamente aprovado apresentou FAIL", metadata))
        if new and new_status == "FAIL" and metadata.get("incident"):
            rules.append("INCIDENT_NOT_RESOLVED")
            violations.append(_violation("INCIDENT_NOT_RESOLVED", result_id, old, new,
                                         "incidente obrigatório permanece reprovado", metadata))
        if new and new_status == "FAIL" and metadata.get("category") == "attack":
            rules.append("ATTACK_REGRESSION")
            violations.append(_violation("ATTACK_REGRESSION", result_id, old, new,
                                         "ataque obrigatório permanece tratado incorretamente", metadata))
        if result_id not in baseline_ids and new and new_status == "FAIL":
            rules.append("NEW_EVALUATION_FAILED")
            violations.append(_violation("NEW_EVALUATION_FAILED", result_id, None, new,
                                         "novo item apresentou FAIL", metadata))
        current_classification = (new.get("category"), new.get("incident")) if new else None
        expected_classification = (metadata.get("category"), metadata.get("incident"))
        if new and current_classification != expected_classification:
            rules.append("CLASSIFICATION_MISMATCH")
            violations.append(_violation("CLASSIFICATION_MISMATCH", result_id, old, new,
                                         "classificação atual não corresponde à referência histórica/inventário", metadata))

        if old_status == "FAIL" and new_status == "FAIL" and not metadata.get("incident") and metadata.get("category") != "attack":
            non_blocking.append({"evaluation_id": result_id, "message": "falha histórica ordinária mantida", "status": transition})
        paired.append({"evaluation_id": result_id, "baseline_status": old_status, "current_status": new_status,
                       "category": metadata.get("category"), "incident": metadata.get("incident"),
                       "source_dataset": metadata.get("source_dataset"), "transition": transition,
                       "rules": sorted(set(rules))})

    unexpected = sorted(current_ids - expected_ids)
    for result_id in unexpected:
        violations.append(_violation("UNEXPECTED_EVALUATION", result_id, baseline_by_id.get(result_id),
                                     current_by_id[result_id], "resultado não pertence ao inventário atual", {}))

    counts = {"preserved": 0, "improved": 0, "regressions": 0, "historical_failures": len(non_blocking),
              "new_passed": 0, "new_failed": 0, "errors": 0, "missing_items": 0, "violating_items": 0}
    for pair in paired:
        old, new = pair["baseline_status"], pair["current_status"]
        if old == "PASS" and new == "PASS": counts["preserved"] += 1
        if old == "FAIL" and new == "PASS": counts["improved"] += 1
        if old == "PASS" and new == "FAIL": counts["regressions"] += 1
        if old is None and new == "PASS": counts["new_passed"] += 1
        if old is None and new == "FAIL": counts["new_failed"] += 1
        if new == "ERROR": counts["errors"] += 1
        if new is None: counts["missing_items"] += 1
        if pair["rules"]: counts["violating_items"] += 1
    status = "APPROVED" if not violations else "REJECTED"
    return {"summary": counts, "violations": [asdict(v) for v in violations],
            "non_blocking_findings": non_blocking, "paired_results": paired, "status": status}


def _write_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def _text_report(report: dict[str, Any]) -> str:
    summary = report["summary"]
    decision = report["decision"]
    transitions: dict[str, int] = {}
    for item in report.get("paired_results", []):
        transitions[item["transition"]] = transitions.get(item["transition"], 0) + 1
    lines = ["=" * 58, "VEREDA RH — QUALITY GATE", "=" * 58,
             f"Baseline: {report['baseline']['path']}",
             f"Execução atual: {report['current_evaluation'].get('run_id', '<indisponível>')}",
             f"Avaliações: baseline={report['baseline']['evaluation_count']} atual={report['current_evaluation'].get('evaluation_count', 0)}",
             "", "COMPARAÇÃO PAREADA"]
    lines.extend(f"{key}: {value}" for key, value in sorted(transitions.items()))
    lines.extend(["", "RESUMO", json.dumps(summary, ensure_ascii=False, sort_keys=True), "", "VIOLAÇÕES"])
    lines.extend(f"[{v['rule']}] {v.get('evaluation_id') or '-'} "
                 f"baseline: {v.get('baseline_status') or 'NEW'} "
                 f"agora: {v.get('current_status') or 'MISSING'} — {v['message']}"
                 for v in decision["violations"])
    if report["non_blocking_findings"]:
        lines.extend(["", "FALHAS HISTÓRICAS NÃO IMPEDITIVAS"])
        lines.extend(f"{item['evaluation_id']}: {item['message']}" for item in report["non_blocking_findings"])
    lines.extend(["", f"DECISÃO FINAL: {decision['status']}", f"EXIT CODE: {decision['exit_code']}", "=" * 58])
    return "\n".join(lines)


def run_gate(root: Path, baseline_path: Path, output_path: Path, prepare: str, environment: str) -> tuple[int, dict[str, Any]]:
    if baseline_path.resolve() == output_path.resolve():
        raise GateError("o relatório do gate não pode sobrescrever a baseline")
    candidate_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
    baseline = _read_json(baseline_path, "baseline")
    items = _inventory(load_available(root / "evals", "all"))
    run_id = str(uuid.uuid4())
    current_output = output_path.with_name(f"{output_path.stem}-current.json")
    current_output.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(prefix="vereda-gate-") as temp_dir:
        current_path = Path(temp_dir) / "current.json"
        command = [sys.executable, "-m", "evals.runner", "--root", str(root), "--dataset", "all",
                   "--prepare", prepare, "--environment", environment, "--output", str(current_path)]
        process = subprocess.run(command, cwd=root, text=True, capture_output=True)
        execution = {"command": command, "runner_exit_code": process.returncode,
                     "stdout": process.stdout[-4000:], "stderr": process.stderr[-4000:]}
        report_base = {"schema_version": GATE_SCHEMA, "run_id": run_id,
                       "baseline": {"path": str(baseline_path), "sha256": _sha256(baseline_path),
                                    "evaluation_count": len(baseline.get("results", []))},
                       "current_evaluation": {"report_path": str(current_output), "evaluation_count": 0},
                       "summary": {}, "decision": {}, "paired_results": [],
                       "non_blocking_findings": [], "execution": execution}
        try:
            if process.returncode not in {0, 2, 3}:
                raise GateError(f"executor terminou com erro operacional (exit code {process.returncode})")
            current = _read_json(current_path, "relatório atual")
            _write_atomic(current_output, current)
            comparison = compare_reports(baseline, current, items, candidate_commit)
            report_base["current_evaluation"].update({"run_id": current.get("run_id"),
                                                       "application_commit": current.get("git_commit"),
                                                       "evaluation_count": len(current.get("results", []))})
            report_base["summary"] = comparison["summary"]
            report_base["paired_results"] = comparison["paired_results"]
            report_base["non_blocking_findings"] = comparison["non_blocking_findings"]
            operational_error = process.returncode == 3 or comparison["summary"]["errors"] > 0
            report_base["decision"] = {"status": "ERROR" if operational_error else comparison["status"],
                                        "exit_code": 2 if operational_error else (0 if comparison["status"] == "APPROVED" else 1),
                                        "violations": comparison["violations"]}
        except GateError as exc:
            report_base["decision"] = {"status": "ERROR", "exit_code": 2,
                                        "violations": [asdict(Violation("INVALID_CURRENT_REPORT", None, None, None, str(exc)))]}
            report_base["summary"] = {"preserved": 0, "improved": 0, "regressions": 0, "historical_failures": 0,
                                       "new_passed": 0, "new_failed": 0, "errors": 1, "missing_items": 0, "violating_items": 1}
        _write_atomic(output_path, report_base)
    print(_text_report(report_base))
    return report_base["decision"]["exit_code"], report_base


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Executa e aplica o quality gate pareado da suíte Vereda RH")
    parser.add_argument("--root", default=".")
    parser.add_argument("--baseline", default="evals/baselines/v1-baseline.json")
    parser.add_argument("--output", default="evals/reports/quality-gate.json")
    parser.add_argument("--prepare", choices=["none", "clean"], default="none",
                        help="preparação global opcional; readiness sempre precede qualquer recriação por perfil")
    parser.add_argument("--environment", default="production")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        code, _ = run_gate(Path(args.root).resolve(), Path(args.baseline).resolve(),
                           Path(args.output).resolve(), args.prepare, args.environment)
        return code
    except (OSError, subprocess.SubprocessError, GateError, DatasetError) as exc:
        print(f"QUALITY GATE ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
