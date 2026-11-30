"""Legacy user endpoint; never expose the global account directory."""

from fastapi import APIRouter, Depends

from app.api.dependencies import get_current_user
from models import User

router = APIRouter()


@router.get("/users")
def get_users(current_user: User = Depends(get_current_user)):
    """Keep compatibility while exposing only the signed-in account."""
    return [{"id": current_user.id, "email": current_user.email}]
