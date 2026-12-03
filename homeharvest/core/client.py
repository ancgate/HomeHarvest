"""
homeharvest.core.client
~~~~~~~~~~~~~~~~~~~~~~~

A steady, process-wide request rate limit per host (fork addition).

Upstream's HTTP layer (core/scrapers/http.py) already caps requests in flight, retries 429/5xx
with backoff and pauses every thread on a 429. This adds an optional requests-per-second limit
on top (scrape_property(requests_per_second=...)), shared by every scraper and thread, and used
by the OpenStreetMap client.
"""

from __future__ import annotations

import random
import threading
import time
from typing import Callable
from urllib.parse import urlparse


def _runtime_sleep(seconds: float) -> None:
    """time.sleep, or a JavaScript timer under Pyodide (upstream's runtime.sleep)."""
    from .scrapers.runtime import sleep
    sleep(seconds)


class RateLimiter:
    """Thread-safe limiter: successive calls are spaced ``1 / rate`` seconds apart (± jitter).

    A caller reserves the next slot under a lock and sleeps outside it, so threads queue up
    instead of bursting.
    """

    def __init__(self, jitter: float = 0.2, clock: Callable[[], float] | None = None,
                 sleep: Callable[[float], None] | None = None):
        self.jitter = jitter
        self._clock = clock
        self._sleep = sleep
        self._lock = threading.Lock()
        self._next = 0.0

    def clock(self) -> float:
        return (self._clock or time.monotonic)()

    def sleep(self, seconds: float) -> None:
        (self._sleep or _runtime_sleep)(seconds)

    def wait(self, rate: float | None) -> float:
        """Block until the caller may send a request at ``rate`` requests/second. Returns the delay."""
        if not rate or rate <= 0:
            return 0.0
        with self._lock:
            now = self.clock()
            start = max(now, self._next)
            interval = (1.0 / rate) * random.uniform(1 - self.jitter, 1 + self.jitter)
            self._next = start + interval
        delay = start - now
        if delay > 0:
            self.sleep(delay)
        return delay


_LIMITERS: dict[str, RateLimiter] = {}
_LIMITERS_LOCK = threading.Lock()


def limiter_for(url: str) -> RateLimiter:
    """The process-wide limiter for a host, shared by every scraper and thread."""
    host = urlparse(url).netloc
    with _LIMITERS_LOCK:
        return _LIMITERS.setdefault(host, RateLimiter())
