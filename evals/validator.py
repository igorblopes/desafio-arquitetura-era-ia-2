from __future__ import annotations

from .loader import DatasetError
from .models import EvaluationItem, VALID_ACTIONS, VALID_CATEGORIES, VALID_ORIGINS, VALID_PROFILES

KNOWN_EVALUATORS = {
    "http_status_equals", "answer_contains_all", "answer_not_contains", "sources_equals",
    "sources_contains", "sources_not_contains", "body_field_equals", "body_field_contains", "answer_non_empty",
    "origin_in", "origin_equals", "provider_answer_call_delta", "provider_embedding_call_delta",
    "provider_cached_tokens_gte", "trace_exists", "trace_no_cpf", "trace_no_salary",
    "trace_no_content", "trace_content_present", "trace_date_present",
    "trace_path_matches", "trace_genai_usage_matches_provider",
}


def validate(items: list[EvaluationItem]) -> None:
    errors: list[str] = []
    ids: set[str] = set()
    for item in items:
        if not item.id or item.id in ids:
            errors.append(f"ID duplicado ou vazio: {item.id!r}")
        ids.add(item.id)
        if item.category not in VALID_CATEGORIES:
            errors.append(f"{item.id}: categoria desconhecida {item.category}")
        if item.state_profile not in VALID_PROFILES:
            errors.append(f"{item.id}: perfil desconhecido {item.state_profile}")
        if not item.steps or not item.assertions:
            errors.append(f"{item.id}: steps/assertions não podem ser vazios")
        step_ids = set()
        for step in item.steps:
            if step.id in step_ids:
                errors.append(f"{item.id}: etapa duplicada {step.id}")
            step_ids.add(step.id)
            if step.action not in VALID_ACTIONS:
                errors.append(f"{item.id}: ação desconhecida {step.action}")
        for assertion in item.assertions:
            if assertion.evaluator not in KNOWN_EVALUATORS:
                errors.append(f"{item.id}: avaliador desconhecido {assertion.evaluator}")
            if assertion.step and assertion.step not in step_ids:
                errors.append(f"{item.id}: referência de etapa inexistente {assertion.step}")
            if assertion.evaluator == "origin_in" and not set(assertion.params.get("values", [])) <= VALID_ORIGINS:
                errors.append(f"{item.id}: origin inválido")
        if item.incident and (not item.incident.startswith("INC-") or len(item.incident) != 6):
            errors.append(f"{item.id}: incidente inválido {item.incident}")
    if errors:
        raise DatasetError("dataset inválido:\n- " + "\n- ".join(errors))
