"""Iteration 7: manage receipt pictures and link receipts to manual expenses."""

import os
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.memberships import require_group_membership
from app.api.routes.receipts import RECEIPT_UPLOAD_DIR
from app.db.session import get_db
from models import Expense, Group, Receipt, User

router = APIRouter(prefix="/receipts", tags=["Receipts"])


class AttachReceiptRequest(BaseModel):
    expense_id: int = Field(gt=0)


class ReceiptPictureResult(BaseModel):
    receipt_id: int
    picture_deleted: bool
    expense_id: int | None


class ReceiptAttachResult(BaseModel):
    receipt_id: int
    expense_id: int
    status: str


def _check_manager(receipt: Receipt, current_user: User, db: Session) -> None:
    membership = require_group_membership(receipt.group_id, current_user, db)
    if receipt.uploader != current_user.id and not membership.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Only the receipt uploader or a group administrator can manage this receipt.",
        )


def _safe_picture_path(file_path: str) -> Path:
    """Never unlink an arbitrary path stored in the database."""
    root = RECEIPT_UPLOAD_DIR.resolve()
    candidate = Path(file_path)
    if not candidate.is_absolute() or candidate.is_symlink():
        raise HTTPException(status_code=409, detail="Receipt picture path is invalid.")
    normalized = candidate.resolve()
    if normalized.parent != root or not normalized.is_file():
        raise HTTPException(
            status_code=409,
            detail="Receipt picture is unavailable or outside the private upload folder.",
        )
    return normalized


@router.get("/{receipt_id}/picture")
def get_receipt_picture(
    receipt_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Stream a private receipt image/PDF to accepted group members.

    Never expose the server's file path or serve arbitrary filesystem paths.
    This endpoint works for both unconfirmed and confirmed receipts, provided
    their original picture has not been deleted.
    """
    receipt = db.get(Receipt, receipt_id)
    if receipt is None:
        raise HTTPException(status_code=404, detail="Receipt not found.")
    require_group_membership(receipt.group_id, current_user, db)
    if receipt.file_path is None:
        raise HTTPException(status_code=404, detail="Receipt picture was removed.")

    content_types = {
        "jpg": "image/jpeg", "jpeg": "image/jpeg",
        "png": "image/png", "pdf": "application/pdf",
        "heic": "image/heic",
    }
    media_type = content_types.get(receipt.file_type)
    if media_type is None:
        raise HTTPException(status_code=415, detail="Receipt picture type is unsupported.")

    picture = _safe_picture_path(receipt.file_path)
    return FileResponse(
        picture,
        media_type=media_type,
        filename=picture.name,
        content_disposition_type="inline",
        headers={
            "Cache-Control": "private, no-store, max-age=0",
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.delete("/{receipt_id}/picture", response_model=ReceiptPictureResult)
def delete_receipt_picture(
    receipt_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _delete_picture(receipt_id, current_user, db)


def _delete_picture(receipt_id, current_user, db, *, automatic=False, expiry_cutoff=None):
    """Preserve extracted items, assignments, and expenses when deleting an image.

    Stage the picture with a same-directory rename before updating PostgreSQL.
    If the database commit fails, rename it back. If the final unlink fails,
    restore both the picture and its database link best-effort. The remaining
    crash window requires the periodic orphan-picture cleanup in It7-9.
    """
    staged = None
    original = None
    committed = False
    original_status = None
    try:
        receipt = db.get(Receipt, receipt_id)
        if receipt is None:
            raise HTTPException(status_code=404, detail="Receipt not found.")
        # Lock the group first, consistent with expense updates.
        db.query(Group).filter(Group.id == receipt.group_id).with_for_update().one()
        receipt = db.get(Receipt, receipt_id, with_for_update=True, populate_existing=True)
        if expiry_cutoff is not None:
            # Recheck under the locks: a reader or confirmation may have changed it.
            if (receipt.expense_id is not None or receipt.status not in
                    ("uploaded", "read", "failed", "abandoned") or receipt.file_path is None):
                db.rollback()
                return None
        elif automatic:
            if receipt.status != "confirmed":
                raise HTTPException(status_code=409, detail="Receipt is not confirmed.")
        else:
            _check_manager(receipt, current_user, db)
        if expiry_cutoff is None and receipt.status in ("uploaded", "reading"):
            raise HTTPException(status_code=409, detail="Wait until receipt reading is complete.")
        if receipt.file_path is None:
            raise HTTPException(status_code=409, detail="Receipt picture was already removed.")

        original = _safe_picture_path(receipt.file_path)
        original_status = receipt.status
        if expiry_cutoff is not None:
            if original.stat().st_mtime > expiry_cutoff:
                db.rollback()
                return None
            # An expired upload can no longer be processed. Keep already extracted data.
            if receipt.status == "uploaded":
                receipt.status = "abandoned"
        staged = original.with_name(f".{original.name}.delete-{uuid4().hex}")
        # Rename stays on the same filesystem; rollback can restore the file.
        os.replace(original, staged)
        receipt.file_path = None
        expense_id = receipt.expense_id
        db.commit()
        committed = True

        try:
            staged.unlink()
        except OSError as exc:
            # Compensate for an unlink failure: restore original image and row.
            os.replace(staged, original)
            try:
                restored = db.get(Receipt, receipt_id, with_for_update=True)
                restored.file_path = str(original)
                restored.status = original_status
                db.commit()
            except Exception:
                db.rollback()
                raise RuntimeError(
                    "Picture deletion failed and the database link could not be restored."
                ) from exc
            raise HTTPException(
                status_code=500,
                detail="Picture could not be deleted; original was preserved.",
            ) from exc

        return ReceiptPictureResult(
            receipt_id=receipt_id, picture_deleted=True, expense_id=expense_id
        )
    except Exception:
        db.rollback()
        if not committed and staged is not None and original is not None and staged.exists():
            os.replace(staged, original)
        raise


@router.post("/{receipt_id}/attach", response_model=ReceiptAttachResult)
def attach_receipt_to_expense(
    receipt_id: int,
    payload: AttachReceiptRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Attach an existing receipt to a manually entered expense; no balance change."""
    try:
        receipt = db.get(Receipt, receipt_id)
        if receipt is None:
            raise HTTPException(status_code=404, detail="Receipt not found.")
        db.query(Group).filter(Group.id == receipt.group_id).with_for_update().one()
        receipt = db.get(Receipt, receipt_id, with_for_update=True, populate_existing=True)
        _check_manager(receipt, current_user, db)

        if receipt.expense_id is not None or receipt.status == "confirmed":
            raise HTTPException(status_code=409, detail="Receipt is already linked to an expense.")
        if receipt.status == "reading":
            raise HTTPException(status_code=409, detail="Cannot attach while AI is reading this receipt.")
        if receipt.file_path is None:
            raise HTTPException(status_code=409, detail="Receipt has no picture to attach.")

        expense = db.get(Expense, payload.expense_id)
        if expense is None:
            raise HTTPException(status_code=404, detail="Expense not found.")
        if expense.group_id != receipt.group_id:
            raise HTTPException(status_code=422, detail="Expense and receipt must belong to the same group.")
        existing = (
            db.query(Receipt.id)
            .filter(Receipt.expense_id == expense.id)
            .first()
        )
        if existing:
            raise HTTPException(status_code=409, detail="Expense already has an attached receipt.")

        receipt.expense_id = expense.id
        receipt.status = "confirmed"
        db.commit()
        return ReceiptAttachResult(
            receipt_id=receipt.id, expense_id=expense.id, status="confirmed"
        )
    except Exception:
        db.rollback()
        raise


def purge_confirmed_picture(receipt_id, db):
    """After confirmation commits, remove the private file if present.

    A cleanup failure must not turn a successful financial save into a failed response.
    The existing deletion helper retains the file/link on failure where possible.
    """
    import logging
    try:
        receipt = db.get(Receipt, receipt_id)
        if receipt is not None and receipt.file_path is not None:
            _delete_picture(receipt_id, None, db, automatic=True)
    except Exception:
        db.rollback()
        logging.getLogger(__name__).warning("Confirmed receipt %s picture cleanup failed", receipt_id, exc_info=True)
