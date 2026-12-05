import unittest
from pathlib import Path

ROOT = Path(__file__).parents[2]


class CollectorConfigTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.compose = (ROOT / "compose.yaml").read_text(encoding="utf-8")
        cls.config = (ROOT / "otel" / "collector-config.yaml").read_text(encoding="utf-8")

    def test_compose_routes_app_to_collector_without_direct_jaeger_otlp(self):
        self.assertIn("otel-collector:", self.compose)
        self.assertIn("OTEL_EXPORTER_OTLP_ENDPOINT: http://otel-collector:4318", self.compose)
        self.assertNotIn("OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318", self.compose)

    def test_collector_has_otlp_http_batch_jaeger_and_health_check(self):
        self.assertIn("endpoint: 0.0.0.0:4318", self.config)
        self.assertIn("transform/redact_pii:", self.config)
        self.assertIn("replace_pattern", self.config)
        self.assertIn("  batch:", self.config)
        self.assertIn("endpoint: jaeger:4317", self.config)
        self.assertIn("  health_check:", self.config)
        self.assertIn("- transform/redact_pii", self.config)


if __name__ == "__main__":
    unittest.main()
