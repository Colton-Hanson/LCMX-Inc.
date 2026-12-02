"""Grant site admin to an account that already exists.

Usage (from backend/): py -3.12 -m scripts.make_site_admin person@example.com
"""

import sys

from app.db.session import SessionLocal
from models import SiteAdmin, User


def grant(email: str) -> str:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email.strip().lower()).first()
        if user is None:
            return "No account with that email."
        if db.query(SiteAdmin).filter(SiteAdmin.user_id == user.id).first() is None:
            db.add(SiteAdmin(user_id=user.id))
            db.commit()
        return "Site admin granted."
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: py -3.12 -m scripts.make_site_admin person@example.com")
        sys.exit(2)
    print(grant(sys.argv[1]))
