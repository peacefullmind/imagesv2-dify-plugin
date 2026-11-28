"""Minimal client for the imagesv2.ai public API (https://imagesv2.ai/gpt-image-2-api)."""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any

import requests

# IMAGESV2_API_BASE only exists for local development against a dev server.
BASE_URL = os.environ.get("IMAGESV2_API_BASE", "https://imagesv2.ai/api/v1")
CLIENT_TAG = "dify-plugin"
TERMINAL = {"success", "failed", "canceled"}


class Imagesv2Error(Exception):
    """API error with the server's machine-readable code."""

    def __init__(self, status: int, code: str, message: str, extra: dict[str, Any] | None = None):
        self.status = status
        self.code = code
        self.extra = extra or {}
        hint = ""
        if code == "insufficient_credits" and self.extra.get("recharge_url"):
            url = str(self.extra["recharge_url"]).replace("utm_source=api", "utm_source=dify")
            hint = f" Top up at {url}"
        elif code == "invalid_api_key":
            hint = " Get a key at https://imagesv2.ai/settings/apikeys?utm_source=dify"
        super().__init__(f"[{code}] {message}{hint}")


@dataclass
class Imagesv2Client:
    api_key: str
    base_url: str = field(default_factory=lambda: BASE_URL)
    timeout: float = 30.0

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "X-Imagesv2-Client": CLIENT_TAG,
            "User-Agent": "imagesv2-dify-plugin/0.0.1",
        }

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        resp = requests.request(
            method, f"{self.base_url}{path}", headers=self._headers(), timeout=self.timeout, **kwargs
        )
        try:
            data = resp.json()
        except ValueError:
            raise Imagesv2Error(resp.status_code, "server_error", resp.text[:200] or "invalid response")
        if resp.status_code >= 400:
            err = data.get("error") or {}
            code = err.get("code", "server_error")
            message = err.get("message", f"HTTP {resp.status_code}")
            extra = {k: v for k, v in err.items() if k not in ("code", "message")}
            raise Imagesv2Error(resp.status_code, code, message, extra)
        return data

    def me(self) -> dict[str, Any]:
        return self._request("GET", "/me")

    def upload(self, files: list[tuple[str, bytes, str]]) -> list[str]:
        """files: (filename, content, mime). Returns hosted URLs for image_urls."""
        payload = [("files", (name, content, mime)) for name, content, mime in files]
        return self._request("POST", "/uploads", files=payload)["urls"]

    def create(self, body: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/images/generations", json=body)

    def task(self, task_id: str) -> dict[str, Any]:
        return self._request("GET", f"/tasks/{task_id}")

    def wait(self, task_id: str, timeout_s: float = 300, interval_s: float = 4) -> dict[str, Any]:
        deadline = time.monotonic() + timeout_s
        while True:
            task = self.task(task_id)
            if task.get("status") in TERMINAL:
                return task
            if time.monotonic() > deadline:
                raise Imagesv2Error(504, "timeout", f"task {task_id} still {task.get('status')} after {int(timeout_s)}s")
            time.sleep(interval_s)
