"""Thread-safe HTTP/1.1 client backed by Python stdlib http.client."""

from __future__ import annotations

import http.client
import json
import time
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlencode, urlparse


@dataclass(frozen=True)
class HttpResponse:
    status: int
    headers: dict[str, str]
    text: str
    json_body: Any
    elapsed_ms: float


class ApiClient:
    """Minimal zero-dependency HTTP client for API contract and concurrency tests."""

    def __init__(self, base_url: str, timeout: float = 20.0) -> None:
        parsed = urlparse(base_url)
        self.scheme = parsed.scheme or "http"
        self.host = parsed.hostname or "app"
        self.port = parsed.port or (443 if self.scheme == "https" else 80)
        self.base_path = parsed.path.rstrip("/")
        self.timeout = timeout

    def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        json_data: Any | None = None,
    ) -> HttpResponse:
        full_path = f"{self.base_path}{path}"
        if params:
            filtered = {k: v for k, v in params.items() if v is not None}
            if filtered:
                full_path = f"{full_path}?{urlencode(filtered)}"

        req_headers: dict[str, str] = {"Accept": "application/json"}
        if headers:
            req_headers.update(headers)

        body_bytes: bytes | None = None
        if json_data is not None:
            body_bytes = json.dumps(json_data).encode("utf-8")
            req_headers.setdefault("Content-Type", "application/json")

        conn_cls = (
            http.client.HTTPSConnection if self.scheme == "https" else http.client.HTTPConnection
        )
        t0 = time.perf_counter()
        conn = conn_cls(self.host, self.port, timeout=self.timeout)
        try:
            conn.request(method.upper(), full_path, body=body_bytes, headers=req_headers)
            resp = conn.getresponse()
            raw = resp.read()
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            resp_headers: dict[str, str] = {}
            for k, v in resp.getheaders():
                lk = k.lower()
                resp_headers[lk] = f"{resp_headers[lk]}, {v}" if lk in resp_headers else v
            text = raw.decode("utf-8", errors="replace")
            parsed_json: Any = None
            if text.strip():
                try:
                    parsed_json = json.loads(text)
                except json.JSONDecodeError:
                    parsed_json = None
            return HttpResponse(
                status=resp.status,
                headers=resp_headers,
                text=text,
                json_body=parsed_json,
                elapsed_ms=elapsed_ms,
            )
        finally:
            conn.close()

    def get(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> HttpResponse:
        return self.request("GET", path, params=params, headers=headers)

    def post(
        self,
        path: str,
        *,
        json_data: Any | None = None,
        headers: dict[str, str] | None = None,
    ) -> HttpResponse:
        return self.request("POST", path, json_data=json_data, headers=headers)
