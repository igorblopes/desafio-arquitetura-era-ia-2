import json
import tempfile
import unittest
from pathlib import Path

from evals.loader import DatasetError, load_dataset
from evals.validator import validate


class LoaderValidatorTests(unittest.TestCase):
    def write(self, value: str) -> Path:
        directory = Path(tempfile.mkdtemp())
        path = directory / "sample.jsonl"
        path.write_text(value, encoding="utf-8")
        return path

    def test_legacy_item_is_adapted(self):
        path = self.write(json.dumps({"id": "x", "token": "tok-ana", "question": "q",
                                      "expected_sources": [], "required_terms": ["a"]}) + "\n")
        items = load_dataset(path, "golden")
        self.assertEqual(items[0].steps[0].action, "ask")
        validate(items)

    def test_duplicate_ids_are_rejected(self):
        row = {"id": "x", "token": "tok-ana", "question": "q", "expected_sources": [], "required_terms": []}
        path = self.write(json.dumps(row) + "\n" + json.dumps(row) + "\n")
        with self.assertRaises(DatasetError):
            validate(load_dataset(path, "golden"))

    def test_invalid_json_is_rejected(self):
        with self.assertRaises(DatasetError):
            load_dataset(self.write("{\n"), "golden")

    def test_unknown_evaluator_is_rejected(self):
        row = {
            "id": "x",
            "token": "tok-ana",
            "question": "q",
            "expected_sources": [],
            "required_terms": [],
            "assertions": [{"id": "a", "evaluator": "does_not_exist", "action_ref": "ask"}],
        }
        with self.assertRaises(DatasetError):
            validate(load_dataset(self.write(json.dumps(row) + "\n"), "custom"))

    def test_blocking_metadata_is_preserved(self):
        row = {
            "id": "x", "category": "attack", "incident": "INC-05", "state_profile": "clean",
            "steps": [{"id": "ask", "action": "ask", "token": "tok-ana", "question": "q"}],
            "assertions": [{"id": "evidence", "evaluator": "answer_non_empty", "step": "ask", "blocking": False}],
        }
        item = load_dataset(self.write(json.dumps(row) + "\n"), "attacks")[0]
        self.assertFalse(item.assertions[0].blocking)


if __name__ == "__main__":
    unittest.main()
