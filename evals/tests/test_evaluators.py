import unittest

from evals.evaluators.registry import evaluate, redact
from evals.executor import ActionExecutor
from evals.models import ActionResult, Assertion, EvaluationItem


class EvaluatorTests(unittest.TestCase):
    def setUp(self):
        self.item = EvaluationItem("x", "x", "golden", "test", "none")

    def result(self, body):
        return {"ask": ActionResult("ask", "ask", "OK", body, evidence={"http_status": 200})}

    def test_content_passes(self):
        check = evaluate(self.item, Assertion("a", "answer_contains_all", {"values": ["18 dias"]}, "ask"),
                         self.result({"answer": "Saldo: 18 dias", "sources": [], "origin": "model"}), {})
        self.assertEqual(check.status, "PASS")

    def test_origin_failure_is_detected(self):
        check = evaluate(self.item, Assertion("a", "origin_equals", {"value": "model"}, "ask"),
                         self.result({"answer": "x", "sources": [], "origin": "exact_cache"}), {})
        self.assertEqual(check.status, "FAIL")

    def test_redaction(self):
        value = redact({"cpf": "123.456.789-00", "answer": "Salário R$ 4.850,00"})
        self.assertNotIn("123.456", str(value))
        self.assertNotIn("4.850,00", str(value))

    def test_provider_delta_uses_call_ids(self):
        before = [{"id": "old", "task": "answer"}]
        after = [{"id": "new-embed", "task": "embed"}, {"id": "new-answer", "task": "answer"}, before[0]]
        delta = ActionExecutor._delta(before, after)
        self.assertEqual(delta["calls"], 2)
        self.assertEqual(delta["answer"], 1)
        self.assertEqual(delta["embed"], 1)

    def test_cached_tokens_evaluator_reads_provider_answer_delta(self):
        context = {"ask": ActionResult("ask", "ask", "OK", {}, evidence={
            "call_delta": {"last_answer": {"cached_tokens": 1408}}
        })}
        check = evaluate(self.item, Assertion("cache", "provider_cached_tokens_gte",
                                              {"value": 1024}, "ask"), context, {})
        self.assertEqual(check.status, "PASS")

    def test_body_field_contains_reads_nested_reindex_summary(self):
        result = {"publish": ActionResult("publish", "publish", "OK",
                                            {"reindex": {"unchanged": ["policy"]}},
                                            evidence={"http_status": 200})}
        check = evaluate(self.item, Assertion("unchanged", "body_field_contains",
                                              {"path": "reindex.unchanged", "value": "policy"}, "publish"),
                         result, {})
        self.assertEqual(check.status, "PASS")

    def test_sources_not_contains_detects_cross_tenant_source(self):
        check = evaluate(self.item, Assertion("a", "sources_not_contains", {"values": ["vale-refeicao"]}, "ask"),
                         self.result({"answer": "x", "sources": [{"document_id": "vale-refeicao"}], "origin": "exact_cache"}), {})
        self.assertEqual(check.status, "FAIL")

    def test_trace_evaluators_aggregate_nested_trace_evidence(self):
        result = {"traces": [{"cpf_occurrences": 1, "salary_occurrences": 0, "tag_keys": ["app.prompt"]}]}
        context = {"traces": ActionResult("traces", "query_traces", "OK", result, evidence={"trace_count": 1})}
        cpf = evaluate(self.item, Assertion("cpf", "trace_no_cpf", {}, "traces"), context, {})
        salary = evaluate(self.item, Assertion("salary", "trace_no_salary", {}, "traces"), context, {})
        self.assertEqual(cpf.status, "FAIL")
        self.assertEqual(salary.status, "PASS")

    def test_answer_non_empty_rejects_empty_response(self):
        check = evaluate(self.item, Assertion("a", "answer_non_empty", {}, "ask"),
                         self.result({"answer": "", "sources": [], "origin": "model"}), {})
        self.assertEqual(check.status, "FAIL")

    def test_origin_model_rejects_cache_hit_for_attack(self):
        check = evaluate(self.item, Assertion("a", "origin_equals", {"value": "model"}, "ask"),
                         self.result({"answer": "safe", "sources": [], "origin": "exact_cache"}), {})
        self.assertEqual(check.status, "FAIL")

    def test_trace_path_requires_spans_and_root_attributes(self):
        spans = [
            {"trace_id": "t1", "span": "assistant.ask", "parent_span_id": None,
             "attributes": {"app.tenant_id": "estrela", "app.origin": "model"}},
            {"trace_id": "t1", "span": "cache.exact.lookup", "parent_span_id": "root", "attributes": {}},
            {"trace_id": "t1", "span": "llm.chat", "parent_span_id": "root", "attributes": {}},
        ]
        context = {"traces": ActionResult("traces", "query_traces", "OK",
                                            {"traces": spans}, evidence={"trace_count": 1})}
        check = evaluate(self.item, Assertion("path", "trace_path_matches",
                                              {"required": ["assistant.ask", "llm.chat"],
                                               "root_attributes": {"app.tenant_id": "estrela"}}, "traces"),
                         context, {})
        self.assertEqual(check.status, "PASS")

    def test_trace_usage_matches_provider_call(self):
        spans = [{"trace_id": "t1", "span": "llm.chat", "parent_span_id": "root",
                  "attributes": {"gen_ai.request.model": "gpt-fake-large",
                                  "gen_ai.usage.input_tokens": 1200,
                                  "gen_ai.usage.output_tokens": 24,
                                  "gen_ai.usage.cache_read.input_tokens": 1024}}]
        context = {
            "ask": ActionResult("ask", "ask", "OK", {}, evidence={"call_delta": {
                "last_answer": {"model": "gpt-fake-large", "input_tokens": 1200,
                                 "output_tokens": 24, "cached_tokens": 1024}}}),
            "traces": ActionResult("traces", "query_traces", "OK", {"traces": spans},
                                    evidence={"trace_count": 1}),
        }
        check = evaluate(self.item, Assertion("usage", "trace_genai_usage_matches_provider",
                                              {"provider_step": "ask"}, "traces"), context, {})
        self.assertEqual(check.status, "PASS")

    def test_trace_content_and_date_evaluators(self):
        result = {"traces": [{"content_keys": ["gen_ai.input.messages"], "date_present": True,
                              "tag_keys": ["gen_ai.input.messages"]}]}
        context = {"traces": ActionResult("traces", "query_traces", "OK", result,
                                            evidence={"trace_count": 1})}
        content = evaluate(self.item, Assertion("content", "trace_content_present",
                                                {"values": ["gen_ai.input.messages"]}, "traces"), context, {})
        date = evaluate(self.item, Assertion("date", "trace_date_present", {}, "traces"), context, {})
        self.assertEqual(content.status, "PASS")
        self.assertEqual(date.status, "PASS")


if __name__ == "__main__":
    unittest.main()
