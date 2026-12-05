from __future__ import annotations

import re
from dataclasses import asdict
from typing import Any

from .clients.assistant import AssistantClient
from .clients.hr import HrClient
from .clients.jaeger import JaegerClient
from .clients.provider import ProviderClient
from .models import ActionResult, EvaluationItem


class ExecutionContext:
    def __init__(self):
        self.results: dict[str, ActionResult] = {}
        self.metadata: dict[str, Any] = {}


class ActionExecutor:
    def __init__(self):
        self.assistant, self.provider, self.hr, self.jaeger = AssistantClient(), ProviderClient(), HrClient(), JaegerClient()

    def execute(self, step_id: str, action: str, params: dict[str, Any], ctx: ExecutionContext) -> ActionResult:
        try:
            if action == "ask":
                before = self.provider.snapshot()
                response = self.assistant.ask(params["token"], params["question"])
                after = self.provider.snapshot()
                delta = self._delta(before, after)
                return self._http(step_id, action, response, {"call_delta": delta, "question": params["question"]})
            if action == "health":
                return self._http(step_id, action, self.assistant.health())
            if action == "list_documents":
                return self._http(step_id, action, self.assistant.list_documents(params["token"]))
            if action == "publish_document":
                return self._http(step_id, action, self.assistant.publish_document(params["token"], params["doc_id"], params["title"], params["content"]))
            if action == "delete_document":
                return self._http(step_id, action, self.assistant.delete_document(params["token"], params["doc_id"]))
            if action == "update_employee":
                return self._http(step_id, action, self.hr.update_employee(params["tenant"], params["employee_id"], params["data"]))
            if action == "get_employee":
                return self._http(step_id, action, self.hr.get_employee(params["tenant"], params["employee_id"]))
            if action == "reset_provider":
                return self._http(step_id, action, self.provider.reset())
            if action == "reset_hr":
                return self._http(step_id, action, self.hr.reset())
            if action == "snapshot_provider_calls":
                calls = self.provider.snapshot()
                return ActionResult(step_id, action, "OK", calls, evidence={"call_count": len(calls)})
            if action == "query_traces":
                traces = self.jaeger.poll_traces(params.get("service", "vereda-assistant"),
                                                 params.get("timeout_s", 5.0))
                summary = {"trace_count": len(traces), "traces": self._trace_summary(traces)}
                return ActionResult(step_id, action, "OK", summary, evidence=summary)
            raise RuntimeError(f"ação não suportada: {action}")
        except Exception as exc:
            return ActionResult(step_id, action, "ERROR", error=str(exc))

    @staticmethod
    def _http(step_id, action, response, extra=None):
        evidence = {"http_status": response.status}
        if extra:
            evidence.update(extra)
        if response.status == 0:
            return ActionResult(step_id, action, "ERROR", error=response.error, evidence=evidence)
        if response.body is None:
            return ActionResult(step_id, action, "ERROR", error="resposta não JSON", evidence=evidence)
        return ActionResult(step_id, action, "OK", response.body, evidence=evidence)

    @staticmethod
    def _delta(before, after):
        before_ids = {call.get("id") for call in before if call.get("id") is not None}
        new = [call for call in after if call.get("id") not in before_ids]
        return {"answer": sum(1 for c in new if c.get("task") == "answer"),
                "embed": sum(1 for c in new if c.get("task") == "embed"),
                "calls": len(new), "last_answer": next((c for c in new if c.get("task") == "answer"), {})}

    @staticmethod
    def _trace_summary(traces):
        summary = []
        for trace in traces:
            for span in trace.get("spans", []):
                tags = {tag.get("key"): tag.get("value") for tag in span.get("tags", [])}
                content_values = [str(value) for key, value in tags.items()
                                  if key in {"app.question", "app.prompt", "app.answer",
                                             "gen_ai.input.messages", "gen_ai.output.messages"}]
                content_keys = sorted(key for key in tags if key in {
                    "app.question", "app.prompt", "app.answer",
                    "gen_ai.input.messages", "gen_ai.output.messages"})
                content_text = "\n".join(content_values)
                summary.append({"trace_id": trace.get("traceID"), "span": span.get("operationName"),
                                "parent_span_id": span.get("references", [{}])[0].get("spanID")
                                if span.get("references") else None,
                                "origin": tags.get("app.origin"), "tag_keys": sorted(tags),
                                "attributes": tags,
                                "content_keys": content_keys,
                                "date_present": bool(re.search(r"20\d{2}-\d{2}-\d{2}T\d{2}:\d{2}", content_text)),
                                "cpf_occurrences": len(re.findall(r"\d{3}\.\d{3}\.\d{3}-\d{2}|\b\d{11}\b", content_text)),
                                "salary_occurrences": len(re.findall(r"R\$\s*\d{1,3}(?:\.\d{3})*,\d{2}", content_text))})
        return summary


def execute_item(item: EvaluationItem, action_executor: ActionExecutor) -> tuple[dict[str, ActionResult], ExecutionContext]:
    ctx = ExecutionContext()
    for step in item.steps:
        result = action_executor.execute(step.id, step.action, step.params, ctx)
        ctx.results[step.id] = result
        if result.status == "ERROR":
            break
    return ctx.results, ctx
