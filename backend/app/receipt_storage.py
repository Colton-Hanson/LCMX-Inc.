"""Where receipt files are stored.

The upload route and the reader must use this same folder. A picture the API
writes and the reader cannot see is marked failed.
"""

import os
from pathlib import Path

# Render's scratch space. Used when no folder is configured, and when the
# configured folder cannot be written (the live service was returning
# PermissionError for that path).
_RENDER_SCRATCH = Path("/tmp/lcmx-receipts")


def _can_write(path: Path) -> bool:
    """True when this process can create a private file in ``path``."""
    try:
        path.mkdir(mode=0o700, parents=True, exist_ok=True)
        probe = path / ".write-probe"
        descriptor = os.open(probe, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        os.close(descriptor)
        probe.unlink()
    except OSError:
        return False
    return True


def receipt_upload_dir() -> Path:
    """The private receipt folder for this process.

    ``RECEIPT_UPLOAD_DIR`` wins when it is set and this process can write
    there. On Render, an unwritable setting (or none) uses ``/tmp``: the
    service disk is ephemeral and that is the scratch space. A local run
    keeps ``backend/uploads/receipts``.
    """
    configured = os.environ.get("RECEIPT_UPLOAD_DIR")
    on_render = os.environ.get("RENDER") == "true"
    if configured:
        path = Path(configured)
        # Local and tests keep the configured path even if this machine
        # cannot create it. Render must not: a bad setting was failing every save.
        if not on_render or _can_write(path):
            return path
    if on_render:
        return _RENDER_SCRATCH
    return Path(__file__).resolve().parents[1] / "uploads" / "receipts"
