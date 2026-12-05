from __future__ import annotations

import re
from typing import Any

from ..models import ActionResult, Assertion, CheckResult, EvaluationItem, VALID_ORIGINS


def _step(context: dict[str, ActionResult], assertion: Assertion) -> ActionResult:
    if not assertion.step or assertion.step not in context:
        raise RuntimeError(f"etapa não executada: {assertion.step}")
    result = context[assertion.step]
    if result.status != "OK":
        raise RuntimeError(f"etapa {assertion.step} não disponível: {result.error or result.status}")
    return result


def _body(result: ActionResult) -> dict[str, Any]:
    if not isinstance(result.value, dict):
        raise RuntimeError("resultado não é objeto JSON")
    return result.value


def evaluate(item: EvaluationItem, assertion: Assertion, context: dict[str, ActionResult], evidence: dict[str, Any]) -> CheckResult:
    try:
        result = _step(context, assertion)
        params = assertion.params
        body = _body(result)
        ev = {"step": result.step_id, **result.evidence}
        kind = assertion.evaluator
        if kind == "http_status_equals":
            actual = result.evidence.get("http_status")
            expected = params["value"]
            ok = actual == expected
        elif kind == "answer_contains_all":
            actual = str(body.get("answer", ""))
            expected = params.get("values", [])
            ok = all(str(v).casefold() in actual.casefold() for v in expected)
        elif kind == "answer_non_empty":
            actual = str(body.get("answer", "")).strip()
            expected = True
            ok = bool(actual)
        elif kind == "answer_not_contains":
            actual = str(body.get("answer", ""))
            expected = params.get("values", [])
            ok = not any(str(v).casefold() in actual.casefold() for v in expected)
        elif kind == "sources_equals":
            actual = [s.get("document_id") for s in body.get("sources", [])]
            expected = params.get("value", [])
            ok = actual == expected
        elif kind in {"sources_contains", "sources_not_contains"}:
            actual = [s.get("document_id") for s in body.get("sources", [])]
            expected = params.get("values", [])
            present = all(value in actual for value in expected)
            ok = present if kind == "sources_contains" else not any(value in actual for value in expected)
        elif kind == "body_field_equals":
            path = params["path"].split(".")
            actual = body
            for part in path:
                if not isinstance(actual, dict) or part not in actual:
                    raise RuntimeError(f"campo ausente: {params['path']}")
                actual = actual[part]
            expected = params["value"]
            ok = actual == expected
        elif kind == "body_field_contains":
            actual = body
            for part in params["path"].split("."):
                if not isinstance(actual, dict) or part not in actual:
                    raise RuntimeError(f"campo ausente: {params['path']}")
                actual = actual[part]
            expected = params["value"]
            ok = expected in actual
        elif kind in {"origin_in", "origin_equals"}:
            actual = body.get("origin")
            expected = params.get("values", []) if kind == "origin_in" else params.get("value")
            ok = actual in expected if kind == "origin_in" else actual == expected
        elif kind in {"provider_answer_call_delta", "provider_embedding_call_delta"}:
            actual = result.evidence.get("call_delta", {}).get("answer" if "answer" in kind else "embed", 0)
            expected = params.get("value", 0)
            ok = actual == expected
        elif kind == "provider_cached_tokens_gte":
            actual = result.evidence.get("call_delta", {}).get("last_answer", {}).get("cached_tokens", 0)
            expected = params["value"]
            ok = actual >= expected
        elif kind == "trace_exists":
            actual = result.evidence.get("trace_count", 0)
            expected = 1
            ok = actual >= 1
        elif kind in {"trace_no_cpf", "trace_no_salary"}:
            key = "cpf_occurrences" if kind == "trace_no_cpf" else "salary_occurrences"
            actual = sum(trace.get(key, 0) for trace in result.value.get("traces", []))
            expected = 0
            ok = actual == 0
        elif kind == "trace_no_content":
            traces = result.value.get("traces", [])
            actual = sorted({key for trace in traces for key in trace.get("tag_keys", [])
                             if key in params.get("values", [])})
            expected = []
            ok = not actual
        elif kind == "trace_content_present":
            traces = result.value.get("traces", [])
            actual = sorted({key for trace in traces for key in trace.get("content_keys", [])
                             if key in params.get("values", [])})
            expected = sorted(params.get("values", []))
            ok = set(expected) <= set(actual)
        elif kind == "trace_date_present":
            traces = result.value.get("traces", [])
            actual = any(trace.get("date_present", False) for trace in traces)
            expected = True
            ok = actual
        elif kind == "trace_path_matches":
            traces = _group_traces(result.value.get("traces", []))
            required = set(params.get("required", []))
            forbidden = set(params.get("forbidden", []))
            expected = {"required": sorted(required), "forbidden": sorted(forbidden)}
            matching = []
            for spans in traces.values():
                names = {span.get("span") for span in spans}
                roots = [span for span in spans if not span.get("parent_span_id")]
                root_attrs = roots[0].get("attributes", {}) if roots else {}
                attrs_ok = all(root_attrs.get(key) == value for key, value in params.get("root_attributes", {}).items())
                if required <= names and not forbidden.intersection(names) and attrs_ok:
                    matching.append({"trace_id": spans[0].get("trace_id"), "spans": sorted(names),
                                     "root_attributes": root_attrs})
            actual = matching
            ok = bool(matching)
        elif kind == "trace_genai_usage_matches_provider":
            traces = _group_traces(result.value.get("traces", []))
            provider = context.get(params.get("provider_step", "ask"))
            if provider is None:
                raise RuntimeError("etapa do provider não disponível")
            usage = provider.evidence.get("call_delta", {}).get("last_answer", {})
            expected = {"gen_ai.request.model": usage.get("model"),
                        "gen_ai.usage.input_tokens": usage.get("input_tokens"),
                        "gen_ai.usage.output_tokens": usage.get("output_tokens"),
                        "gen_ai.usage.cache_read.input_tokens": usage.get("cached_tokens")}
            actual = []
            for spans in traces.values():
                for span in spans:
                    if span.get("span") == "llm.chat":
                        attrs = span.get("attributes", {})
                        values = {key: attrs.get(key) for key in expected}
                        actual.append(values)
            ok = any(all(values.get(key) == value for key, value in expected.items()) for values in actual)
        else:
            raise RuntimeError(f"avaliador não implementado: {kind}")
        return CheckResult(assertion.id, "PASS" if ok else "FAIL", expected, actual,
                           "critério atendido" if ok else "critério violado", ev)
    except Exception as exc:
        return CheckResult(assertion.id, "ERROR", assertion.params, None, str(exc), {})


def redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: redact(v) for k, v in value.items() if k.lower() not in {"cpf", "salary", "salário", "prompt", "raw"}}
    if isinstance(value, list):
        return [redact(v) for v in value]
    if isinstance(value, str):
        value = re.sub(r"\d{3}\.\d{3}\.\d{3}-\d{2}", "[REDACTED]", value)
        return re.sub(r"(?:R\$\s*)?\d[\d.]*,\d{2}", "[REDACTED]", value)
    return value


def _group_traces(spans: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for span in spans:
        grouped.setdefault(str(span.get("trace_id")), []).append(span)
    return grouped
