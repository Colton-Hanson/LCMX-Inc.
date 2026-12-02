"""Refuse a site admin on customer routes, and a customer on /admin. Login stays open so the check has a session to refuse."""

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.requests import Request

from app.api.dependencies import lookup_user
from app.api.routes.admin import is_site_admin
from app.core.security import SESSION_COOKIE_NAME
from app.db.session import SessionLocal
from models import AdminAccessLog

PUBLIC = {
    ("GET", "/"),
    ("GET", "/health"),
    ("POST", "/auth/register"),
    ("POST", "/auth/login"),
    ("POST", "/admin/login"),
}


def is_admin_path(path: str) -> bool:
    return path == "/admin" or path.startswith("/admin/")


def site_admin_may_call(path: str) -> bool:
    # Logout is the only customer route a site admin still needs.
    return is_admin_path(path) or path == "/auth/logout"


def guard_admin_boundary(app: FastAPI) -> None:
    @app.middleware("http")
    async def boundary(request: Request, call_next):
        path = request.url.path
        if (request.method, path) in PUBLIC:
            return await call_next(request)

        db = SessionLocal()
        denied = False
        try:
            user = lookup_user(db, request.cookies.get(SESSION_COOKIE_NAME))
            if user is not None:
                site = is_site_admin(db, user.id)
                denied = (site and not site_admin_may_call(path)) or (not site and is_admin_path(path))
                if denied:
                    db.add(AdminAccessLog(actor_id=user.id, path=path[:255]))
                    db.commit()
        finally:
            db.close()

        if denied:
            return JSONResponse(status_code=403, content={"detail": "Access denied."})
        return await call_next(request)
