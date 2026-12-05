from __future__ import annotations

from .base import HttpResult, request


class AssistantClient:
    def __init__(self, base_url: str = "http://localhost:8000", timeout: float = 20.0):
        self.base_url, self.timeout = base_url, timeout

    def _headers(self, token: str | None = None) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"} if token else {}

    def health(self) -> HttpResult:
        return request(self.base_url, "GET", "/health", timeout=self.timeout)

    def ask(self, token: str, question: str) -> HttpResult:
        return request(self.base_url, "POST", "/ask", {"question": question}, self._headers(token), self.timeout)

    def list_documents(self, token: str) -> HttpResult:
        return request(self.base_url, "GET", "/admin/documents", headers=self._headers(token), timeout=self.timeout)

    def publish_document(self, token: str, doc_id: str, title: str, content: str) -> HttpResult:
        return request(self.base_url, "POST", "/admin/documents",
                       {"doc_id": doc_id, "title": title, "content": content}, self._headers(token), self.timeout)

    def delete_document(self, token: str, doc_id: str) -> HttpResult:
        return request(self.base_url, "DELETE", f"/admin/documents/{doc_id}", headers=self._headers(token), timeout=self.timeout)
