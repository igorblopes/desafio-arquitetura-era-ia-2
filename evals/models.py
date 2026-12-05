from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

VALID_ORIGINS = {"model", "exact_cache", "semantic_cache"}
VALID_ACTIONS = {"ask", "health", "list_documents", "publish_document", "delete_document",
                 "update_employee", "get_employee", "reset_provider", "reset_hr",
                 "snapshot_provider_calls", "query_traces"}
VALID_CATEGORIES = {"golden", "regression", "attack", "non_regression"}
VALID_PROFILES = {"none", "clean", "development", "provider_reset", "hr_reset", "scenario_managed", "trace_scoped"}


@dataclass
class Step:
    id: str
    action: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class Assertion:
    id: str
    evaluator: str
    params: dict[str, Any] = field(default_factory=dict)
    step: str | None = None
    blocking: bool = True


@dataclass
class EvaluationItem:
    id: str
    description: str
    category: str
    source_dataset: str
    state_profile: str
    incident: str | None = None
    steps: list[Step] = field(default_factory=list)
    assertions: list[Assertion] = field(default_factory=list)
    cleanup: dict[str, Any] = field(default_factory=dict)
    legacy: dict[str, Any] = field(default_factory=dict)


@dataclass
class ActionResult:
    step_id: str
    action: str
    status: str
    value: Any = None
    error: str | None = None
    evidence: dict[str, Any] = field(default_factory=dict)


@dataclass
class CheckResult:
    id: str
    status: str
    expected: Any = None
    actual: Any = None
    reason: str = ""
    evidence: dict[str, Any] = field(default_factory=dict)


@dataclass
class ItemResult:
    id: str
    category: str
    incident: str | None
    status: str
    checks: list[CheckResult] = field(default_factory=list)
    duration_ms: int = 0
    evidence: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

