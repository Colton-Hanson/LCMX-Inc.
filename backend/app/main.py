from app.api.routes.budgets import router as budgets_router
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.openapi.docs import get_swagger_ui_html
from app.api.rate_limit import install_rate_limit
from app.api.admin_boundary import guard_admin_boundary
from app.api.routes.receipt_management import router as receipt_management_router

from app.api.routes.health import router as health_router
from app.api.routes.auth import router as auth_router
from app.api.routes.profile import router as profile_router
from app.api.routes.groups import router as groups_router
from app.api.routes.invitations import router as invitations_router
from app.api.routes.memberships import router as memberships_router
from app.api.routes.events import router as events_router, group_events_router
from app.api.routes.activity import router as activity_router
from app.api.routes.analysis import router as analysis_router
from app.api.routes.admin import router as admin_router
from app.api.routes import expenses, receipts, receipt_items, expense_mutations, receipt_confirmation


app = FastAPI(
    title="Shared Expense Management API",
    version="0.1.0",
)

@app.exception_handler(RequestValidationError)
async def safe_validation_error(request: Request, exc: RequestValidationError):
    # Never echo raw submitted values (including passwords or verification tokens).
    errors = [{key: error[key] for key in ("loc", "msg", "type") if key in error}
              for error in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": errors})


app.include_router(receipt_management_router)
app.include_router(expenses.router)
app.include_router(receipts.router)
app.include_router(receipt_items.router)
app.include_router(expense_mutations.router)
app.include_router(receipt_confirmation.router)
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(groups_router)
app.include_router(invitations_router)
app.include_router(memberships_router)
app.include_router(events_router)
app.include_router(group_events_router)
app.include_router(activity_router)
app.include_router(analysis_router)
app.include_router(budgets_router)
app.include_router(admin_router)

guard_admin_boundary(app)
install_rate_limit(app)


@app.get("/api/docs", include_in_schema=False)
def api_docs():
    return get_swagger_ui_html(openapi_url="/openapi.json", title=app.title + " — API docs")

@app.get("/")
def root():
    return {
        "message": "Shared Expense Management API"
    }

from app.api.routes import settlements
app.include_router(settlements.router)


# ---- Receipt reader auto-start (added Dec 7 2026 by Cole; see CHANGES_DEC7.md) ----
# Starts ../receipt-reader/worker.py in a background daemon thread when the backend starts, so the reader
# runs with the backend and logs to the same terminal. It is skipped under pytest and when
# RECEIPT_READER_AUTOSTART=0, and it never stops the backend if the reader cannot start.
import logging as _logging
import os as _os
import sys as _sys
from pathlib import Path as _Path

_READER_DIR = _Path(__file__).resolve().parents[2] / "receipt-reader"


@app.on_event("startup")
def _start_receipt_reader():
    log = _logging.getLogger("reader")
    if _os.environ.get("RECEIPT_READER_AUTOSTART", "1") == "0" or "pytest" in _sys.modules:
        return
    if not (_READER_DIR / "worker.py").is_file():
        log.warning("receipt reader not started: %s is missing", _READER_DIR)
        return
    try:
        if str(_READER_DIR) not in _sys.path:
            _sys.path.insert(0, str(_READER_DIR))
        import worker as _receipt_worker  # the reader's own worker.py; loads receipt-reader/.env itself

        _receipt_worker.start_in_background()
        log.warning("receipt reader started in the background (set RECEIPT_READER_AUTOSTART=0 to turn it off)")
    except Exception as error:  # a missing package or bad setting must never take the API down
        log.warning("receipt reader not started: %s", type(error).__name__)
