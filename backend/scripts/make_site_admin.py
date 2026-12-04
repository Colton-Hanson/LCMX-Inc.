"""Bootstrap the first separate admin account: python -m scripts.make_site_admin email@example.com"""
import getpass
import sys
from pydantic import ValidationError
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.schemas.auth import RegisterRequest
from models import Admin_Users


def main(email: str):
    try:
        payload = RegisterRequest(email=email, password=getpass.getpass('New admin password: '))
    except ValidationError as exc:
        for error in exc.errors(include_input=False, include_context=False, include_url=False):
            print(f"{'.'.join(map(str, error['loc']))}: {error['msg']}", file=sys.stderr)
        raise SystemExit(1) from None
    db = SessionLocal()
    try:
        if db.query(Admin_Users).filter(Admin_Users.is_active.is_(True)).first():
            raise SystemExit('An active admin already exists; use the admin API to grant access.')
        db.add(Admin_Users(email=str(payload.email).lower(), password_hash=hash_password(payload.password), is_active=True))
        db.commit()
        print('Separate admin account created.')
    finally:
        db.close()


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python -m scripts.make_site_admin email@example.com')
    main(sys.argv[1])
