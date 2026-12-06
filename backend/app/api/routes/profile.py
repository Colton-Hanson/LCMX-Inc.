import os
from io import BytesIO
from pathlib import Path

import jwt
from PIL import Image, ImageOps, UnidentifiedImageError

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.schemas.profile import (
    EmailChangeConfirmRequest,
    EmailChangeRequest,
    ProfileResponse,
    ProfileUpdateRequest,
)
from models import User
from app.core.security import (
    create_email_verification_token,
    decode_email_verification_token,
)


router = APIRouter(
    prefix="/profile",
    tags=["Profile"],
)


@router.get(
    "",
    response_model=ProfileResponse,
)
def get_profile(
    current_user: User = Depends(get_current_user),
):
    return current_user


@router.patch(
    "",
    response_model=ProfileResponse,
)
def update_profile(
    profile_update: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    updates = profile_update.model_dump(
        exclude_unset=True
    )

    for field, value in updates.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return current_user


@router.post("/email-change")
def request_email_change(
    email_change: EmailChangeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_email = str(email_change.new_email).strip().lower()

    if new_email == current_user.email.lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New email must be different from the current email.",
        )

    existing_user = (
        db.query(User)
        .filter(User.email == new_email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="That email address is already in use.",
        )

    current_user.pending_email = new_email

    db.commit()

    verification_token = create_email_verification_token(
        current_user.id,
        new_email,
    )

    return {
        "message": "Email change requested. Verification is required before the new email takes effect.",

        # Development/demo only.
        # Replace this with actual email delivery later.
        "verification_token": verification_token,
    }

@router.post("/email-change/confirm")
def confirm_email_change(
    confirmation: EmailChangeConfirmRequest,
    db: Session = Depends(get_db),
):
    try:
        user_id, new_email = (
            decode_email_verification_token(
                confirmation.token
            )
        )

    except (
        jwt.InvalidTokenError,
        ValueError,
        KeyError,
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token.",
        )

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if (
        not user
        or not user.pending_email
        or user.pending_email.lower()
        != new_email.lower()
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token.",
        )

    existing_user = (
        db.query(User)
        .filter(
            User.email == new_email,
            User.id != user.id,
        )
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="That email address is already in use.",
        )

    user.email = new_email
    user.pending_email = None
    user.email_verified = True

    db.commit()

    return {
        "message": "Email address verified and updated."
    }


# ---- Profile photo (Dec 6; see frontend/CHANGES_DEC6.md) ----------------------------------------------------------
# The profile already had a photo_url column and PATCH accepted a path inside uploads/, but there was no way to
# upload a picture. These three routes add it. The file is checked with Pillow, cropped to a square, made 256 px wide
# and saved again as a JPEG (so nothing from the original file, including hidden metadata, is kept).
PROFILE_PHOTO_DIR = Path(os.getenv("PROFILE_PHOTO_DIR", str(Path(__file__).resolve().parents[3] / "uploads" / "profile_photos")))
MAX_PHOTO_BYTES = int(os.getenv("MAX_PROFILE_PHOTO_MB", "2")) * 1024 * 1024
MAX_PHOTO_PIXELS = 25_000_000
PHOTO_SIZE = 256


def _photo_path(user_id: int) -> Path:
    return PROFILE_PHOTO_DIR / f"{int(user_id)}.jpg"


@router.post("/photo", response_model=ProfileResponse)
def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = file.file.read(MAX_PHOTO_BYTES + 1)
    if len(data) > MAX_PHOTO_BYTES:
        raise HTTPException(status_code=413, detail=f"The photo is larger than {MAX_PHOTO_BYTES // (1024 * 1024)} MB.")
    if not data:
        raise HTTPException(status_code=422, detail="The uploaded file is empty.")
    try:
        with Image.open(BytesIO(data)) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"} or image.width * image.height > MAX_PHOTO_PIXELS:
                raise ValueError("unsupported image")
            image.load()
            picture = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError, Image.DecompressionBombError):
        raise HTTPException(status_code=422, detail="Choose a JPEG, PNG or WebP picture that opens normally.")
    picture = ImageOps.fit(picture, (PHOTO_SIZE, PHOTO_SIZE), method=Image.Resampling.LANCZOS)
    PROFILE_PHOTO_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    picture.save(_photo_path(current_user.id), format="JPEG", quality=85)
    current_user.photo_url = f"uploads/profile_photos/{current_user.id}.jpg"
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/photo")
def get_profile_photo(current_user: User = Depends(get_current_user)):
    path = _photo_path(current_user.id)
    if not current_user.photo_url or not path.is_file():
        raise HTTPException(status_code=404, detail="No profile photo.")
    return FileResponse(path, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=0, must-revalidate"})


@router.delete("/photo", response_model=ProfileResponse)
def delete_profile_photo(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _photo_path(current_user.id).unlink(missing_ok=True)
    current_user.photo_url = None
    db.commit()
    db.refresh(current_user)
    return current_user

