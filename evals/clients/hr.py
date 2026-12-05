from __future__ import annotations

from .base import HttpResult, request


class HrClient:
    def __init__(self, base_url: str = "http://localhost:8091", timeout: float = 10.0):
        self.base_url, self.timeout = base_url, timeout

    def get_employee(self, tenant: str, employee_id: str) -> HttpResult:
        return request(self.base_url, "GET", f"/tenants/{tenant}/employees/{employee_id}", timeout=self.timeout)

    def update_employee(self, tenant: str, employee_id: str, data: dict) -> HttpResult:
        return request(self.base_url, "PATCH", f"/admin/tenants/{tenant}/employees/{employee_id}", data, timeout=self.timeout)

    def reset(self) -> HttpResult:
        return request(self.base_url, "POST", "/admin/reset", timeout=self.timeout)
