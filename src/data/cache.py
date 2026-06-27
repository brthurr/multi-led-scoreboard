"""Simple in-process TTL cache so the main poll loop doesn't re-hit
upstream league APIs more often than config["rotation"]["poll_interval_seconds"].
"""

from __future__ import annotations

import time
from typing import Any, Callable


class TTLCache:
    def __init__(self, ttl_seconds: float):
        self.ttl_seconds = ttl_seconds
        self._store: dict[str, tuple[float, Any]] = {}

    def get_or_fetch(self, key: str, fetch_fn: Callable[[], Any]) -> Any:
        now = time.monotonic()
        cached = self._store.get(key)
        if cached and (now - cached[0]) < self.ttl_seconds:
            return cached[1]

        value = fetch_fn()
        self._store[key] = (now, value)
        return value

    def invalidate(self, key: str | None = None) -> None:
        if key is None:
            self._store.clear()
        else:
            self._store.pop(key, None)
