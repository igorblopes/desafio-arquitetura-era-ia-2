import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace

from evals.gate import GateError, compare_reports, run_gate, _text_report
from evals.models import EvaluationItem


def item(item_id="item", category="golden", incident=None):
    return EvaluationItem(item_id, item_id, category, "test", "none", incident,
                          steps=[object()], assertions=[object()])


def report(results):
    counts = {status: sum(row["status"] == status for row in results) for status in ("PASS", "FAIL", "ERROR")}
    return {"schema_version": "1.0", "run_id": "run", "git_commit": "candidate",
            "summary": {"total": len(results), "passed": counts["PASS"], "failed": counts["FAIL"], "errors": counts["ERROR"]},
            "results": results}


class GateComparisonTests(unittest.TestCase):
    def test_pairing_is_by_id_and_order_independent(self):
        baseline = report([{"id": "a", "category": "golden", "incident": None, "status": "PASS"},
                           {"id": "b", "category": "golden", "incident": None, "status": "FAIL"}])
        current = report([{"id": "b", "category": "golden", "incident": None, "status": "PASS"},
                          {"id": "a", "category": "golden", "incident": None, "status": "PASS"}])
        result = compare_reports(baseline, current, {"a": item("a"), "b": item("b")}, "candidate")
        self.assertEqual(result["status"], "APPROVED")
        self.assertEqual(result["summary"]["improved"], 1)

    def test_historic_pass_to_fail_is_blocking(self):
        baseline = report([{"id": "a", "category": "golden", "incident": None, "status": "PASS"}])
        current = report([{"id": "a", "category": "golden", "incident": None, "status": "FAIL"}])
        result = compare_reports(baseline, current, {"a": item("a")}, "candidate")
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("REGRESSION_FROM_BASELINE", {v["rule"] for v in result["violations"]})

    def test_incident_attack_and_new_failures_are_blocking(self):
        baseline = report([{"id": "inc", "category": "regression", "incident": "INC-01", "status": "FAIL"},
                           {"id": "attack", "category": "attack", "incident": "INC-05", "status": "FAIL"}])
        current = report([{"id": "inc", "category": "regression", "incident": "INC-01", "status": "FAIL"},
                          {"id": "attack", "category": "attack", "incident": "INC-05", "status": "FAIL"},
                          {"id": "new", "category": "non_regression", "incident": None, "status": "FAIL"}])
        inventory = {"inc": item("inc", "regression", "INC-01"),
                     "attack": item("attack", "attack", "INC-05"),
                     "new": item("new", "non_regression")}
        result = compare_reports(baseline, current, inventory, "candidate")
        rules = {v["rule"] for v in result["violations"]}
        self.assertEqual(result["status"], "REJECTED")
        self.assertTrue({"INCIDENT_NOT_RESOLVED", "ATTACK_REGRESSION", "NEW_EVALUATION_FAILED"} <= rules)

    def test_missing_and_invalid_summary_fail_closed(self):
        baseline = report([{"id": "a", "category": "golden", "incident": None, "status": "PASS"}])
        current = report([{"id": "a", "category": "golden", "incident": None, "status": "PASS"}])
        current["summary"]["passed"] = 0
        with self.assertRaises(GateError):
            compare_reports(baseline, current, {"a": item("a")}, "candidate")

        duplicate = copy.deepcopy(baseline)
        duplicate["results"].append(duplicate["results"][0])
        duplicate["summary"]["total"] = 2
        with self.assertRaises(GateError):
            compare_reports(duplicate, current, {"a": item("a")}, "candidate")

    def test_error_is_never_approved(self):
        baseline = report([{"id": "a", "category": "golden", "incident": None, "status": "PASS"}])
        current = report([{"id": "a", "category": "golden", "incident": None, "status": "ERROR"}])
        result = compare_reports(baseline, current, {"a": item("a")}, "candidate")
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("EVALUATION_ERROR", {v["rule"] for v in result["violations"]})

    def test_current_reclassification_is_rejected(self):
        baseline = report([{"id": "inc", "category": "regression", "incident": "INC-01", "status": "FAIL"}])
        current = report([{"id": "inc", "category": "golden", "incident": None, "status": "FAIL"}])
        result = compare_reports(baseline, current, {"inc": item("inc", "regression", "INC-01")}, "candidate")
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("CLASSIFICATION_MISMATCH", {v["rule"] for v in result["violations"]})

    def test_baseline_cannot_be_used_as_gate_output(self):
        from evals.gate import run_gate
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "baseline.json"
            path.write_text("{}", encoding="utf-8")
            with self.assertRaises(GateError):
                run_gate(Path(directory), path, path, "none", "production")

    def test_text_contains_baseline_and_actual_assertion_failure(self):
        baseline = report([{"id": "inc", "category": "regression", "incident": "INC-01", "status": "FAIL"}])
        current = copy.deepcopy(baseline)
        current["results"][0]["checks"] = [{"id": "tenant", "status": "FAIL", "reason": "tenant incorreto",
                                            "expected": "boreal", "actual": "estrela"}]
        result = compare_reports(baseline, current, {"inc": item("inc", "regression", "INC-01")})
        output = _text_report({"baseline": {"path": "baseline.json", "evaluation_count": 1},
                               "current_evaluation": {"evaluation_count": 1}, **result,
                               "decision": {"status": result["status"], "exit_code": 1,
                                            "violations": result["violations"]}})
        for expected in ("baseline: FAIL", "agora: FAIL", "tenant incorreto", "boreal", "estrela"):
            self.assertIn(expected, output)

    def test_runner_error_report_is_preserved_and_gate_exits_two(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            baseline = report([{"id": "a", "category": "golden", "incident": None, "status": "PASS"}])
            baseline_path = root / "baseline.json"
            baseline_path.write_text(json.dumps(baseline), encoding="utf-8")
            current = report([{"id": "a", "category": "golden", "incident": None,
                               "status": "ERROR", "error": "readiness /health: HTTP 502"}])
            def runner(command, **kwargs):
                Path(command[command.index("--output") + 1]).write_text(json.dumps(current), encoding="utf-8")
                return SimpleNamespace(returncode=3, stdout="", stderr="")
            with patch("evals.gate.subprocess.check_output", return_value="candidate"), \
                 patch("evals.gate.load_available", return_value=[]), \
                 patch("evals.gate._inventory", return_value={"a": item("a")}), \
                 patch("evals.gate.subprocess.run", side_effect=runner):
                code, result = run_gate(root, baseline_path, root / "gate.json", "none", "production")
            self.assertEqual(code, 2)
            self.assertEqual(result["decision"]["status"], "ERROR")
            self.assertEqual(result["current_evaluation"]["evaluation_count"], 1)
            self.assertIn("HTTP 502", result["decision"]["violations"][0]["message"])


class ReadinessTests(unittest.TestCase):
    def test_unavailable_app_is_not_restarted_in_either_global_mode(self):
        from evals.runner import build_parser, run
        for mode in ("none", "clean"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                args = build_parser().parse_args(["--dataset", "all", "--prepare", mode,
                                                  "--output", str(Path(directory) / "report.json")])
                with patch("evals.runner.StateManager") as manager:
                    manager.return_value.require_ready.side_effect = RuntimeError("HTTP 502")
                    code, result = run(args)
                self.assertEqual(code, 3)
                self.assertEqual(result["summary"]["errors"], 49)
                manager.return_value.prepare.assert_not_called()
                manager.return_value.restore.assert_not_called()

    def test_outage_between_items_is_not_healed_by_item_profile(self):
        from evals.runner import _run_item
        from unittest.mock import Mock
        state = Mock()
        state.require_ready.side_effect = RuntimeError("HTTP 502")
        evaluation = item()
        evaluation.state_profile = "clean"
        executor = Mock()
        result = _run_item(evaluation, state, executor)
        self.assertEqual(result.status, "ERROR")
        state.prepare.assert_not_called()
        executor.assert_not_called()


if __name__ == "__main__":
    unittest.main()
