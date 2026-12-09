"""Iteration 6 receipt upload. AI processing and receipt polling are separate steps."""

from datetime import date
from decimal import Decimal
from io import BytesIO
import logging
import os
from pathlib import Path
from typing import NoReturn
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import BaseModel
from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.memberships import require_group_membership
from app.db.session import get_db
from app.receipt_storage import receipt_upload_dir
from models import Item, Receipt, Receipt_Item, User
from app.services.receipt_amounts import AMOUNT_FIELDS, ReceiptAmounts

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    # HEIC stays unreadable until pillow-heif is installed. JPEG, PNG, and WebP still work.
    pass


router = APIRouter(prefix="/receipts", tags=["Receipts"])

# Defaults until the team agrees on the upload limits; overridable in .env.
MAX_RECEIPT_BYTES = int(os.getenv("MAX_RECEIPT_MB", "10")) * 1024 * 1024
RECEIPT_UPLOAD_DIR = receipt_upload_dir()
# A 48MP phone photo is about 48 million pixels. Above this, decoding can exhaust a small host.
MAX_IMAGE_PIXELS = 80_000_000
STORED_JPEG_SIDE = 1600
STORED_JPEG_QUALITY = 85
# iPhone photos are often MPO (a JPEG plus a gain map). Pillow reports that as MPO, not JPEG.
_PILLOW_FORMATS = {
    "jpg": {"JPEG", "MPO"},
    "png": {"PNG"},
    "webp": {"WEBP"},
    "heic": {"HEIF", "HEIC"},
}
_IMAGE_EXTENSIONS = {
    ".jpg": "jpg",
    ".jpeg": "jpg",
    ".png": "png",
    ".webp": "webp",
    ".heic": "heic",
    ".heif": "heic",
}
_MIME_TYPES = {
    "jpg": {"image/jpeg", "image/pjpeg", "image/jpg", "application/octet-stream", ""},
    "png": {"image/png", "image/x-png", "application/octet-stream", ""},
    "webp": {"image/webp", "application/octet-stream", ""},
    "heic": {
        "image/heic", "image/heif", "image/heic-sequence", "image/heif-sequence",
        "application/octet-stream", "",
    },
    "pdf": {"application/pdf", "application/x-pdf", "application/octet-stream", ""},
}
_SUPPORTED_MESSAGE = "Only JPEG, PNG, WebP, HEIC, and PDF receipts are supported."
_SUPPORTED_ACTION = "Choose a .jpg, .jpeg, .png, .webp, .heic, or .pdf file."
_IMAGE_OPEN_ERRORS = (UnidentifiedImageError, OSError, SyntaxError, ValueError)


class _ImageTooLarge(Exception):
    """The picture has more pixels than this service can decode safely."""


class ReceiptItemResponse(BaseModel):
    id: int
    name: str | None
    quantity: int
    unit_price: Decimal
    line_total: Decimal
    position: int


class ReceiptDetailResponse(ReceiptAmounts):
    id: int
    group_id: int
    uploader: int
    expense_id: int | None
    status: str
    store: str | None
    store_location: str | None
    receipt_date: date | None
    file_type: str | None = None  # 'img' marks a receipt typed in by hand (no picture)
    items: list[ReceiptItemResponse]


class ReceiptUploadResponse(BaseModel):
    id: int
    group_id: int
    uploader: int
    status: str
    file_type: str
    size: int


def _upload_error(http_status: int, code: str, message: str, action: str) -> NoReturn:
    raise HTTPException(
        status_code=http_status,
        detail={"code": code, "message": message, "action": action},
    )


def _reject_unreadable_image(kind: str) -> NoReturn:
    if kind == "jpg":
        _upload_error(422, "corrupt_file", "The JPEG image could not be read safely.",
                      "Try another image or take a new photo.")
    _upload_error(422, "corrupt_file", "The image could not be read safely.",
                  "Try another image or take a new photo.")


def _reject_huge_image() -> NoReturn:
    _upload_error(422, "corrupt_file", "The image is too large to read safely.",
                  "Try another image or take a new photo.")


def _normalize_image(data: bytes, kind: str) -> bytes:
    """A small RGB JPEG with no leftover camera metadata.

    The reader and Haiku both take JPEG. PNG, WebP, HEIC, and iPhone MPO photos
    are converted here so the stored file is one type.
    """
    if kind == "jpg" and not data.startswith(b"\xff\xd8\xff"):
        _upload_error(422, "corrupt_file", "This is not a valid JPEG image.",
                      "Try another image or take a new photo.")
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format not in _PILLOW_FORMATS[kind]:
                raise ValueError("unexpected image format")
            if image.width < 1 or image.height < 1 or image.width * image.height > MAX_IMAGE_PIXELS:
                raise _ImageTooLarge
            image.load()
            turned = ImageOps.exif_transpose(image)
            if turned is None:
                raise ValueError("image could not be turned")
            picture = turned.convert("RGB")
            picture.load()
            # convert() can keep EXIF, and it can return the same image. Drop the
            # metadata and encode before the source file is closed.
            picture.info.clear()
            picture.thumbnail((STORED_JPEG_SIDE, STORED_JPEG_SIDE), Image.Resampling.LANCZOS)
            output = BytesIO()
            picture.save(output, format="JPEG", quality=STORED_JPEG_QUALITY)
            return output.getvalue()
    except _ImageTooLarge:
        _reject_huge_image()
    except Image.DecompressionBombError:
        _reject_huge_image()
    except _IMAGE_OPEN_ERRORS:
        _reject_unreadable_image(kind)


def _validate_file(upload: UploadFile, data: bytes) -> tuple[str, bytes]:
    """Return the stored file type and bytes after inspecting the actual file data.

    Pictures come back as a JPEG. A PDF comes back unchanged.
    """
    if not data:
        _upload_error(422, "corrupt_file", "The uploaded file is empty.",
                      "Choose a nonempty photo or PDF.")

    extension = Path(upload.filename or "").suffix.lower()
    kind = _IMAGE_EXTENSIONS.get(extension)
    if kind is None and extension == ".pdf":
        kind = "pdf"
    if kind is None:
        _upload_error(415, "wrong_format", _SUPPORTED_MESSAGE, _SUPPORTED_ACTION)

    mime_type = (upload.content_type or "").lower().split(";", 1)[0].strip()
    if mime_type not in _MIME_TYPES[kind]:
        _upload_error(415, "wrong_format", "The file's reported type does not match its extension.",
                      "Choose a JPEG, PNG, WebP, HEIC, or PDF exported from your device.")

    if kind == "pdf":
        if not data.startswith(b"%PDF-"):
            _upload_error(422, "corrupt_file", "This is not a valid PDF.",
                          "Export a new PDF and try again.")
        try:
            pdf = PdfReader(BytesIO(data), strict=False)
            if pdf.is_encrypted or len(pdf.pages) == 0:
                raise ValueError("Encrypted or empty PDF")
        except Exception:
            _upload_error(422, "corrupt_file", "The PDF could not be read or is password protected.",
                          "Upload a readable, unprotected PDF.")
        return "pdf", data

    return "jpg", _normalize_image(data, kind)


class ManualReceiptRequest(BaseModel):
    group_id: int
    store: str | None = None
    store_location: str | None = None
    receipt_date: date | None = None


@router.post("/manual", status_code=status.HTTP_201_CREATED, response_model=ReceiptUploadResponse)
def create_manual_receipt(
    payload: ManualReceiptRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """A receipt typed in by hand (Dec 6; see frontend/CHANGES_DEC6.md).

    It is an ordinary receipt row that is already `read`, with no picture (file_path is null, file_type 'img', size 0).
    The person then adds its items with PUT /receipts/{id}/items and saves it with POST /receipts/{id}/confirm,
    exactly like a scanned receipt, so the expense gets the same items, tax/tip and mini receipt.
    """
    if payload.group_id <= 0:
        raise HTTPException(status_code=422, detail="Choose a group.")
    require_group_membership(payload.group_id, current_user, db)
    store = (payload.store or "").strip() or None
    location = (payload.store_location or "").strip() or None
    if (store and len(store) > 255) or (location and len(location) > 255):
        raise HTTPException(status_code=422, detail="Store name and location must be 255 characters or fewer.")
    receipt = Receipt(
        group_id=payload.group_id, uploader=current_user.id, expense_id=None, file_path=None,
        file_type="img", size=0, status="read", store=store, store_location=location,
        receipt_date=payload.receipt_date or date.today(),
    )
    db.add(receipt)
    db.commit()
    db.refresh(receipt)
    return ReceiptUploadResponse(id=receipt.id, group_id=receipt.group_id, uploader=receipt.uploader,
                                 status=receipt.status, file_type=receipt.file_type, size=receipt.size)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ReceiptUploadResponse)
def upload_receipt(
    group_id: int = Form(gt=0),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Save a private receipt and create a row with status=uploaded."""
    require_group_membership(group_id, current_user, db)

    # Only read up to the limit + 1 byte, regardless of reported Content-Length.
    data = file.file.read(MAX_RECEIPT_BYTES + 1)
    if len(data) > MAX_RECEIPT_BYTES:
        _upload_error(413, "file_too_large", "The receipt exceeds the upload size limit.",
                      "Choose a smaller file or compress it before uploading.")

    file_type, data = _validate_file(file, data)
    destination = RECEIPT_UPLOAD_DIR / f"{uuid4().hex}.{file_type}"

    try:
        RECEIPT_UPLOAD_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
        # Private, exclusive creation. The client-supplied filename is never used.
        descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as output:
            output.write(data)

        receipt = Receipt(
            group_id=group_id,
            uploader=current_user.id,
            expense_id=None,
            file_path=str(destination.resolve()),
            file_type=file_type,
            size=len(data),
            status="uploaded",
        )
        db.add(receipt)
        db.commit()
        db.refresh(receipt)
    except Exception as error:
        # The type only. A database error message can include the connection URL.
        logging.getLogger("receipts").error("receipt upload failed (%s)", type(error).__name__)
        db.rollback()
        destination.unlink(missing_ok=True)
        _upload_error(500, "upload_failed", "The receipt could not be saved.",
                      "Please try uploading again.")

    return ReceiptUploadResponse(
        id=receipt.id,
        group_id=receipt.group_id,
        uploader=receipt.uploader,
        status=receipt.status,
        file_type=receipt.file_type,
        size=receipt.size,
    )


@router.get("/{receipt_id}", response_model=ReceiptDetailResponse)
def get_receipt(
    receipt_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Polling endpoint: only accepted members can view receipt metadata and items.

    The private file path is deliberately excluded from the API response.
    """
    receipt = db.get(Receipt, receipt_id)
    if receipt is None:
        raise HTTPException(status_code=404, detail="Receipt not found.")

    require_group_membership(receipt.group_id, current_user, db)

    rows = (
        db.query(Item)
        .join(Receipt_Item, Receipt_Item.item_id == Item.id)
        .filter(Receipt_Item.receipt_id == receipt_id)
        .order_by(Item.position, Item.id)
        .all()
    )

    return ReceiptDetailResponse(
        id=receipt.id,
        group_id=receipt.group_id,
        uploader=receipt.uploader,
        expense_id=receipt.expense_id,
        status=receipt.status,
        store=receipt.store,
        store_location=receipt.store_location,
        receipt_date=receipt.receipt_date,
        file_type=receipt.file_type,
        **{field: getattr(receipt, field) for field in AMOUNT_FIELDS},
        items=[
            ReceiptItemResponse(
                id=item.id,
                name=item.name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                line_total=item.line_total,
                position=item.position,
            )
            for item in rows
        ],
    )
