"""Block administrative identities from customer data and vice versa."""
import re

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.requests import Request

from app.api.dependencies import lookup_user
from app.api.routes.admin import lookup_admin, revoke_admin_session
from app.core.security import SESSION_COOKIE_NAME
from app.db.session import SessionLocal
from models import Admin_Access_Log

PUBLIC = {('GET', '/'), ('GET', '/health'), ('POST', '/auth/register'),
          ('POST', '/auth/login'), ('POST', '/admin/login')}
ADMIN_ROUTES = {('GET', '/admin/summary'), ('GET', '/admin/access-log'),
                ('GET', '/admin/me'), ('POST', '/admin/logout'),
                ('GET', '/admin/users'), ('POST', '/admin/users')}


def is_admin_path(path: str) -> bool:
    return path == '/admin' or path.startswith('/admin/')


def allowed_admin_route(method: str, path: str) -> bool:
    return (method, path) in ADMIN_ROUTES or (method == 'DELETE' and bool(re.fullmatch(r'/admin/users/[0-9]+', path)))


def audit_path(path: str) -> str:
    # Store only route families, not arbitrary customer identifiers or user-supplied strings.
    root = path.split('/')[1] if '/' in path else ''
    if is_admin_path(path):
        return path if path in {p for _, p in ADMIN_ROUTES} else '/admin/*'
    if root in {'groups', 'expenses', 'receipts', 'events', 'balances', 'auth', 'profile',
                'activity', 'notifications', 'budgets', 'users', 'invitations'}:
        return '/' + root + '/*'
    return '/other/*'


def guard_admin_boundary(app: FastAPI) -> None:
    @app.middleware('http')
    async def boundary(request: Request, call_next):
        path, method = request.url.path, request.method
        if (method, path) in PUBLIC:
            return await call_next(request)
        token = request.cookies.get(SESSION_COOKIE_NAME)
        if not token and not is_admin_path(path):
            return await call_next(request)
        db = SessionLocal()
        denied = None
        try:
            admin = lookup_admin(db, token)
            if admin and (method, path) == ('POST', '/auth/logout'):
                # Compatibility with the existing frontend logout button.
                revoke_admin_session(db, token)
            elif admin and not allowed_admin_route(method, path):
                denied = 403
            elif not admin and is_admin_path(path):
                denied = 403 if lookup_user(db, token) else 401
            if denied:
                db.add(Admin_Access_Log(admin_id=admin.id if admin else None,
                                        path=audit_path(path), method=method,
                                        reason='Access denied' if denied == 403 else 'Authentication required'))
                db.commit()
        finally:
            db.close()
        if denied:
            return JSONResponse(status_code=denied, content={'detail': 'Access denied.' if denied == 403 else 'Authentication required.'})
        return await call_next(request)
