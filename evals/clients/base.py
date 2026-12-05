from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


@dataclass
class HttpResult:
    status: int
    body: Any = None
    raw: str = ""
    error: str | None = None


def request(base: str, method: str, path: str, body: dict | None = None,
            headers: dict[str, str] | None = None, timeout: float = 10.0) -> HttpResult:
    data = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    merged = {"Accept": "application/json"}
    if body is not None:
        merged["Content-Type"] = "application/json"
    if headers:
        merged.update(headers)
    req = urllib.request.Request(base.rstrip("/") + path, data=data, headers=merged, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
            try:
                parsed = json.loads(raw) if raw else None
            except json.JSONDecodeError:
                parsed = None
            return HttpResult(response.status, parsed, raw)
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            parsed = None
        return HttpResult(exc.code, parsed, raw, f"HTTP {exc.code}")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return HttpResult(0, None, "", str(exc))


def require_json(result: HttpResult) -> Any:
    if result.error:
        raise RuntimeError(result.error)
    if result.body is None:
        raise RuntimeError("resposta não é JSON")
    return result.body
