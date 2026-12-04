"""Daily removal of expired unconfirmed receipt pictures, not extracted records."""
import logging
import time

from app.api.routes.receipt_management import _delete_picture
from models import Receipt

RETENTION_SECONDS = 7 * 24 * 60 * 60


def cleanup_expired_pictures(db, *, now=None):
    cutoff = (time.time() if now is None else now) - RETENTION_SECONDS
    ids = [row[0] for row in db.query(Receipt.id).filter(
        Receipt.file_path.is_not(None), Receipt.expense_id.is_(None),
        Receipt.status.in_(("uploaded", "read", "failed", "abandoned")),
    ).all()]
    db.rollback()  # release the initial read transaction before per-receipt locks
    result = {"deleted": 0, "skipped": 0, "failed": 0}
    for receipt_id in ids:
        try:
            deleted = _delete_picture(receipt_id, None, db, expiry_cutoff=cutoff)
            result["deleted" if deleted else "skipped"] += 1
        except Exception:
            db.rollback()
            result["failed"] += 1
            logging.getLogger(__name__).warning("Receipt %s expiry cleanup failed", receipt_id)
    return result
