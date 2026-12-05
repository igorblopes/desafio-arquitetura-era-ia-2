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
        first_seen: float | None = None
        while time.monotonic() < deadline:
            last = self.traces(service)
            if last:
                first_seen = first_seen or time.monotonic()
                # OTel BatchSpanProcessor pode exportar os spans de uma mesma
                # requisição em lotes sucessivos. Aguarde um pequeno settle
                # para não avaliar um trace parcial.
                if time.monotonic() - first_seen >= 2.0:
                    return self.traces(service)
            time.sleep(interval_s)
        return last
