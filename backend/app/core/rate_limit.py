import time
from collections import defaultdict, deque
from threading import Lock
from typing import Callable

from fastapi import Request

from app.core.exceptions import RateLimitError


class InMemoryRateLimiter:
    """Thread-safe sliding window rate limiter per client key."""

    def __init__(self) -> None:
        self._buckets: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            bucket = self._buckets[key]
            while bucket and bucket[0] < cutoff:
                bucket.popleft()
            if len(bucket) >= max_requests:
                raise RateLimitError(
                    f"Vượt quá giới hạn {max_requests} yêu cầu trong {window_seconds} giây."
                )
            bucket.append(now)

    def reset(self) -> None:
        with self._lock:
            self._buckets.clear()


rate_limiter = InMemoryRateLimiter()


def limit_requests(scope: str, max_requests: int, window_seconds: int) -> Callable:
    """FastAPI dependency factory to rate-limit sensitive endpoints."""

    async def _dependency(request: Request) -> None:
        client_host = request.client.host if request.client else "unknown"
        auth_header = request.headers.get("authorization", "")[-16:]
        key = f"{scope}:{client_host}:{auth_header}"
        rate_limiter.check(key, max_requests=max_requests, window_seconds=window_seconds)

    return _dependency
