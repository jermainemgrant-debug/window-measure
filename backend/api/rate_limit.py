"""Small shared rate limiter with an Upstash REST backend and local fallback."""

from __future__ import annotations

import hashlib
import json
import os
import threading
import time
import urllib.parse
import urllib.error
import urllib.request

_local_lock = threading.Lock()
_local_windows: dict[str, list[float]] = {}


def _settings() -> tuple[int, int]:
    try:
        maximum = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "30"))
        window = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))
    except ValueError as exc:
        raise RuntimeError("rate-limit settings must be integers") from exc
    if maximum < 1 or window < 1:
        raise RuntimeError("rate-limit settings must be positive")
    return maximum, window


def _client_key(client_id: str) -> str:
    digest = hashlib.sha256(client_id.encode("utf-8")).hexdigest()
    return f"window-measure:rate:{digest}"


def _upstash_command(command: str, *parts: str) -> int:
    base_url = os.getenv("UPSTASH_REDIS_REST_URL", "").rstrip("/")
    token = os.getenv("UPSTASH_REDIS_REST_TOKEN", "")
    if not base_url or not token:
        raise RuntimeError("Upstash is not configured")
    encoded = "/".join(urllib.parse.quote(part, safe="") for part in (command, *parts))
    request = urllib.request.Request(
        f"{base_url}/{encoded}",
        headers={"Authorization": f"Bearer {token}"},
    )
    try:
        with urllib.request.urlopen(request, timeout=2) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError("Upstash rate-limit request failed") from exc
    result = payload.get("result")
    if not isinstance(result, (int, float, str)):
        raise RuntimeError("Upstash returned an invalid rate-limit response")
    return int(result)


def enforce(client_id: str) -> None:
    """Raise ``RateLimitExceeded`` when the client exceeds its configured limit."""
    maximum, window = _settings()
    key = _client_key(client_id)
    if os.getenv("UPSTASH_REDIS_REST_URL") and os.getenv("UPSTASH_REDIS_REST_TOKEN"):
        count = _upstash_command("incr", key)
        if count == 1:
            _upstash_command("expire", key, str(window))
        if count > maximum:
            raise RateLimitExceeded
        return

    now = time.monotonic()
    with _local_lock:
        recent = [stamp for stamp in _local_windows.get(key, []) if now - stamp < window]
        if len(recent) >= maximum:
            raise RateLimitExceeded
        recent.append(now)
        _local_windows[key] = recent


class RateLimitExceeded(Exception):
    """The configured request budget has been exhausted."""
