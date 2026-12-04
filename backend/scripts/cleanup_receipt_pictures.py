"""Run daily from backend: python -m scripts.cleanup_receipt_pictures."""
import json
from app.db.session import SessionLocal
from app.services.receipt_cleanup import cleanup_expired_pictures

if __name__ == "__main__":
    with SessionLocal() as db:
        result = cleanup_expired_pictures(db)
    print(json.dumps(result))
    raise SystemExit(1 if result["failed"] else 0)
