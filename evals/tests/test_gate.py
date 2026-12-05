import copy
import tempfile
import unittest
from pathlib import Path

from evals.gate import GateError, compare_reports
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


if __name__ == "__main__":
    unittest.main()
