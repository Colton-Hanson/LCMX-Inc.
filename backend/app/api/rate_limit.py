"""Small process-local limiter for expensive public/write endpoints."""
import math
from threading import Lock
from time import monotonic

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

LIMITS = {'/auth/login': 15, '/admin/login': 15, '/auth/register': 10, '/receipts': 20}


class RateLimiter:
    def __init__(self, window=60, max_keys=10000, clock=monotonic):
        self.window = window
        self.max_keys = max_keys
        self.clock = clock
        self.entries = {}
        self.lock = Lock()
        self.next_cleanup = 0

    def check(self, key, limit):
        now = self.clock()
        with self.lock:
            if now >= self.next_cleanup:
                self.entries = {k: v for k, v in self.entries.items() if v[0] > now}
                self.next_cleanup = now + self.window
            expires, count = self.entries.get(key, (now + self.window, 0))
            if expires <= now:
                expires, count = now + self.window, 0
            if key not in self.entries and len(self.entries) >= self.max_keys:
                return self.window
            if count >= limit:
                return max(1, math.ceil(expires - now))
            self.entries[key] = (expires, count + 1)
            return None

    def clear(self):
        with self.lock:
            self.entries.clear()
            self.next_cleanup = 0


def install_rate_limit(app: FastAPI):
    limiter = RateLimiter()
    app.state.rate_limiter = limiter

    @app.middleware('http')
    async def rate_limit(request: Request, call_next):
        path = request.url.path.rstrip('/')
        limit = LIMITS.get(path) if request.method == 'POST' else None
        if limit is not None:
            # Uvicorn may populate client from a trusted reverse proxy. Never
            # trust arbitrary forwarding headers here.
            host = request.client.host if request.client else 'unknown'
            retry = limiter.check((host, path), limit)
            if retry is not None:
                return JSONResponse(status_code=429, content={'detail': 'Too many requests. Try again later.'}, headers={'Retry-After': str(retry)})
        return await call_next(request)
