"""Where receipt files are stored.

The upload route and the reader must use this same folder. A picture the API
writes and the reader cannot see is marked failed.
"""

import os
from pathlib import Path


def receipt_upload_dir() -> Path:
    """The private receipt folder for this process.

    ``RECEIPT_UPLOAD_DIR`` wins when it is set. On Render, with that unset,
    files go to ``/tmp/lcmx-receipts``: the service disk is ephemeral and
    ``/tmp`` is the writable scratch space. A local run keeps
    ``backend/uploads/receipts``.
    """
    configured = os.environ.get("RECEIPT_UPLOAD_DIR")
    if configured:
        return Path(configured)
    if os.environ.get("RENDER") == "true":
        return Path("/tmp/lcmx-receipts")
    return Path(__file__).resolve().parents[1] / "uploads" / "receipts"
