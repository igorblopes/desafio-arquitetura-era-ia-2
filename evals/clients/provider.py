from __future__ import annotations

from .base import HttpResult, request


class ProviderClient:
    def __init__(self, base_url: str = "http://localhost:8090", timeout: float = 10.0):
        self.base_url, self.timeout = base_url, timeout

    def calls(self, last: int = 500) -> HttpResult:
        return request(self.base_url, "GET", f"/admin/calls?last={last}", timeout=self.timeout)

    def usage(self) -> HttpResult:
        return request(self.base_url, "GET", "/admin/usage", timeout=self.timeout)

    def reset(self) -> HttpResult:
        return request(self.base_url, "POST", "/admin/reset", timeout=self.timeout)

    def snapshot(self) -> list[dict]:
        result = self.calls()
        if result.error or not isinstance(result.body, list):
            raise RuntimeError(result.error or "provider calls inválido")
        return result.body
