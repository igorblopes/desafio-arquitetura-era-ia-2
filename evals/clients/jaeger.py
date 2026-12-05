from __future__ import annotations

import time

from .base import request


class JaegerClient:
    def __init__(self, base_url: str = "http://localhost:16686", timeout: float = 10.0):
        self.base_url, self.timeout = base_url, timeout

    def services(self) -> list[str]:
        result = request(self.base_url, "GET", "/api/services", timeout=self.timeout)
        if result.error or not isinstance(result.body, dict):
            raise RuntimeError(result.error or "Jaeger services inválido")
        return result.body.get("data", [])

    def traces(self, service: str = "vereda-assistant", limit: int = 500) -> list[dict]:
        result = request(self.base_url, "GET", f"/api/traces?service={service}&limit={limit}", timeout=self.timeout)
        if result.error or not isinstance(result.body, dict):
            raise RuntimeError(result.error or "Jaeger traces inválido")
        return result.body.get("data", [])

    def poll_traces(self, service: str, timeout_s: float = 5.0, interval_s: float = .25) -> list[dict]:
        deadline = time.monotonic() + timeout_s
        last: list[dict] = []
        while time.monotonic() < deadline:
            last = self.traces(service)
            if last:
                return last
            time.sleep(interval_s)
        return last
