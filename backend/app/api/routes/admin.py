"""Site admin login and the counts-only dashboard. A customer account is refused with the same words as a bad password."""

import time

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.auth import start_session
from app.core.security import verify_password
from app.db.session import get_db
from app.schemas.auth import LoginRequest
from models import AdminAccessLog, SiteAdmin, User

router = APIRouter(prefix="/admin", tags=["Admin"])

# Same sentence as POST /auth/login so a failure does not reveal that an admin account exists.
LOGIN_ERROR = "Invalid email or password."

# ponytail: process start, not a host clock. Restarts reset the number.
STARTED = time.monotonic()


def is_site_admin(db: Session, user_id: int) -> bool:
    return db.query(SiteAdmin.user_id).filter(SiteAdmin.user_id == user_id).first() is not None


def require_site_admin(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> User:
    if not is_site_admin(db, current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return current_user


@router.post("/login")
def admin_login(login: LoginRequest, response: Response, db: Session = Depends(get_db)):
    email = str(login.email).strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(login.password, user.password_hash) or not is_site_admin(db, user.id):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=LOGIN_ERROR)
    return start_session(user, response, db)


@router.get("/summary")
def admin_summary(_admin: User = Depends(require_site_admin), db: Session = Depends(get_db)):
    # ponytail: flagged_issues stays 0 until something in the product flags an issue.
    return {
        "uptime_seconds": int(time.monotonic() - STARTED),
        "denied_attempts": db.query(func.count(AdminAccessLog.id)).scalar() or 0,
        "total_users": db.query(func.count(User.id)).scalar() or 0,
        "flagged_issues": 0,
    }


@router.get("/access-log")
def admin_access_log(_admin: User = Depends(require_site_admin), db: Session = Depends(get_db)):
    rows = (
        db.query(AdminAccessLog)
        .order_by(AdminAccessLog.id.desc())
        .limit(100)
        .all()
    )
    return [
        {"actor_id": row.actor_id, "path": row.path, "at": row.created_at.isoformat()}
        for row in rows
    ]
