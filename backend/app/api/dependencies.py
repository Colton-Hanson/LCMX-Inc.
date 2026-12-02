from datetime import datetime, timezone

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    SESSION_COOKIE_NAME,
    hash_session_token,
)
from app.db.session import get_db
from models import User, UserSession


def authentication_required():
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required.",
    )


def lookup_user(db: Session, session_token: str | None) -> User | None:
    """The user behind a session cookie, or None. Callers decide whether that is a 401."""
    if not session_token:
        return None

    token_hash = hash_session_token(session_token)
    current_time = datetime.now(timezone.utc)
    session = (
        db.query(UserSession)
        .filter(
            UserSession.token_hash == token_hash,
            UserSession.revoked.is_(False),
            UserSession.expires_at > current_time,
        )
        .first()
    )
    if not session:
        return None
    return db.query(User).filter(User.id == session.user_id).first()


def get_current_user(
    session_token: str | None = Cookie(
        default=None,
        alias=SESSION_COOKIE_NAME,
    ),
    db: Session = Depends(get_db),
):
    user = lookup_user(db, session_token)
    if not user:
        authentication_required()
    return user