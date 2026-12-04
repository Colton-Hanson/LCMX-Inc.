"""Separate site-admin credentials, sessions and aggregate-only dashboard."""
import secrets
import time
from datetime import datetime, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    COOKIE_SECURE, SESSION_COOKIE_NAME, generate_session_token, get_session_expiration,
    get_session_max_age, hash_password, hash_session_token, verify_password,
)
from app.db.session import get_db
from app.schemas.auth import LoginRequest, RegisterRequest
from app.services.admin_access_rules import GENERIC_LOGIN_ERROR, can_revoke_admin
from models import AdminAccessLog, Admin_Access_Log, Admin_Users, AdminSession, User

router = APIRouter(prefix='/admin', tags=['Admin'])
STARTED = time.monotonic()
DUMMY_HASH = hash_password(secrets.token_urlsafe(32))


def lookup_admin(db: Session, token: str | None):
    if not token:
        return None
    return (
        db.query(Admin_Users).join(AdminSession, AdminSession.admin_id == Admin_Users.id)
        .filter(AdminSession.token_hash == hash_session_token(token),
                AdminSession.revoked.is_(False), AdminSession.expires_at > datetime.now(timezone.utc),
                Admin_Users.is_active.is_(True)).first()
    )


def revoke_admin_session(db: Session, token: str | None):
    if token:
        db.query(AdminSession).filter(AdminSession.token_hash == hash_session_token(token)).update(
            {'revoked': True}, synchronize_session=False)
        db.commit()


def require_site_admin(token: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME),
                       db: Session = Depends(get_db)):
    admin = lookup_admin(db, token)
    if admin is None:
        raise HTTPException(status_code=401, detail='Authentication required.')
    return admin


def admin_info(admin):
    return {'id': admin.id, 'email': admin.email, 'name': admin.name, 'is_active': bool(admin.is_active)}


@router.post('/login')
def admin_login(login: LoginRequest, response: Response, db: Session = Depends(get_db)):
    admin = db.query(Admin_Users).filter(Admin_Users.email == str(login.email).strip().lower()).first()
    matches = verify_password(login.password, admin.password_hash if admin else DUMMY_HASH)
    if not admin or not matches or not admin.is_active:
        raise HTTPException(status_code=401, detail=GENERIC_LOGIN_ERROR)
    raw = generate_session_token()
    db.add(AdminSession(admin_id=admin.id, token_hash=hash_session_token(raw), expires_at=get_session_expiration()))
    db.commit()
    # Same browser cookie name as customer login, but a separate token table.
    response.set_cookie(SESSION_COOKIE_NAME, raw, httponly=True, secure=COOKIE_SECURE,
                        samesite='lax', max_age=get_session_max_age(), path='/')
    return {'message': 'Login successful', 'user': admin_info(admin)}


@router.get('/me')
def admin_me(admin=Depends(require_site_admin)):
    return admin_info(admin)


@router.post('/logout')
def admin_logout(response: Response, token: str | None = Cookie(default=None, alias=SESSION_COOKIE_NAME),
                 _admin=Depends(require_site_admin), db: Session = Depends(get_db)):
    revoke_admin_session(db, token)
    response.delete_cookie(SESSION_COOKIE_NAME, path='/', httponly=True, secure=COOKIE_SECURE, samesite='lax')
    return {'message': 'Logout successful'}


@router.get('/summary')
def admin_summary(_admin=Depends(require_site_admin), db: Session = Depends(get_db)):
    return {
        'uptime_seconds': int(time.monotonic() - STARTED),
        'denied_attempts': (db.query(func.count(Admin_Access_Log.id)).scalar() or 0)
                           + (db.query(func.count(AdminAccessLog.id)).scalar() or 0),
        'total_users': db.query(func.count(User.id)).scalar() or 0,
        'flagged_issues': 0,
    }


@router.get('/access-log')
def admin_access_log(_admin=Depends(require_site_admin), db: Session = Depends(get_db)):
    rows = db.query(Admin_Access_Log).order_by(Admin_Access_Log.id.desc()).limit(100).all()
    # Do not expose customer identifiers or arbitrary private resource paths.
    return [{'actor_id': row.admin_id, 'path': row.path, 'at': row.created_at.isoformat(),
             'method': row.method, 'reason': row.reason} for row in rows]


@router.get('/users')
def list_admins(_admin=Depends(require_site_admin), db: Session = Depends(get_db)):
    return [admin_info(a) for a in db.query(Admin_Users).order_by(Admin_Users.id).all()]


@router.post('/users', status_code=201)
def grant_admin(payload: RegisterRequest, admin=Depends(require_site_admin), db: Session = Depends(get_db)):
    email = str(payload.email).strip().lower()
    if db.query(Admin_Users).filter(Admin_Users.email == email).first():
        raise HTTPException(status_code=409, detail='An admin account with this email already exists.')
    account = Admin_Users(email=email, password_hash=hash_password(payload.password),
                          is_active=True, created_by=admin.id)
    db.add(account)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail='An admin account with this email already exists.') from exc
    db.refresh(account)
    return admin_info(account)


@router.delete('/users/{admin_id}')
def revoke_admin(admin_id: int, _admin=Depends(require_site_admin), db: Session = Depends(get_db)):
    # Lock all active accounts in stable order so concurrent revocations cannot remove the last one.
    active = db.query(Admin_Users).filter(Admin_Users.is_active.is_(True)).order_by(Admin_Users.id).with_for_update().all()
    active_ids = {a.id for a in active}
    if admin_id not in active_ids:
        raise HTTPException(status_code=404, detail='Active admin not found.')
    if not can_revoke_admin(target_admin_id=admin_id, active_admin_ids=active_ids):
        raise HTTPException(status_code=409, detail='Cannot revoke the last active admin.')
    next(a for a in active if a.id == admin_id).is_active = False
    db.query(AdminSession).filter(AdminSession.admin_id == admin_id).update({'revoked': True}, synchronize_session=False)
    db.commit()
    return {'message': 'Admin access revoked.'}
