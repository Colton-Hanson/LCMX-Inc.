"""Serve the built site and the API from one host.

The browser calls `/api/...` and the session cookie is SameSite=lax, so the
site and the API have to share an origin. In local development Vite strips
`/api` and serves the pages. A production build has no proxy, so this process
does both when `frontend/dist` is present.
"""

from pathlib import Path

from starlette.responses import FileResponse, PlainTextResponse

# Docs and the health check stay on the API even when the site is built.
_API_PASSTHROUGH = ("/health", "/docs", "/redoc", "/openapi.json")


def frontend_dist() -> Path | None:
    """The Vite build, or nothing when this checkout has not been built."""
    dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if (dist / "index.html").is_file():
        return dist.resolve()
    return None


def stripped_api_path(path: str) -> str | None:
    """Turn `/api/balances` into `/balances`. Leave `/api/docs` on its own route."""
    if path == "/api/docs" or path.startswith("/api/docs/"):
        return None
    if path == "/api":
        return "/"
    if path.startswith("/api/"):
        rest = path[4:]
        return rest if rest.startswith("/") else "/" + rest
    return None


def _accepts_html(scope) -> bool:
    # A browser navigation asks for text/html. API calls and tests do not,
    # so a page such as /balances can still be the JSON route for those callers.
    for key, value in scope.get("headers") or []:
        if key.lower() == b"accept" and b"text/html" in value.lower():
            return True
    return False


def _is_api_passthrough(path: str) -> bool:
    if path == "/api/docs" or path.startswith("/api/docs/"):
        return True
    return path == "/health" or any(path == item or path.startswith(item + "/") for item in _API_PASSTHROUGH)


def frontend_response(dist: Path, path: str, accepts_html: bool) -> FileResponse | PlainTextResponse | None:
    """A built file, the app shell for a client route, or nothing so the API can answer."""
    root = dist.resolve()
    relative = path.lstrip("/")
    if relative:
        candidate = (root / relative).resolve()
        try:
            candidate.relative_to(root)
        except ValueError:
            return PlainTextResponse("Not found", status_code=404)
        if candidate.is_file():
            return FileResponse(candidate)
        # A missing script or image should not come back as the HTML shell.
        if Path(relative).suffix:
            return PlainTextResponse("Not found", status_code=404)
    if accepts_html and (root / "index.html").is_file():
        return FileResponse(root / "index.html")
    return None


class SameOriginFrontend:
    """Strip `/api` and, for browser navigations, serve `frontend/dist`."""

    def __init__(self, app, dist: Path):
        self.app = app
        self.dist = Path(dist)

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        path = scope.get("path") or "/"
        stripped = stripped_api_path(path)
        if stripped is not None:
            scope = dict(scope)
            scope["path"] = stripped
            scope["raw_path"] = stripped.encode("utf-8")
            await self.app(scope, receive, send)
            return
        if _is_api_passthrough(path):
            await self.app(scope, receive, send)
            return
        if scope.get("method") in ("GET", "HEAD"):
            response = frontend_response(self.dist, path, _accepts_html(scope))
            if response is not None:
                await response(scope, receive, send)
                return
        await self.app(scope, receive, send)
