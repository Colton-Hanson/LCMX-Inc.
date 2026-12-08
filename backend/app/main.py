import logging
import os
import sys
import threading
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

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
from app.api.routes.budgets import router as budgets_router
from app.api.routes.admin import router as admin_router
from app.api.routes import expenses, receipts, receipt_items, expense_mutations, receipt_confirmation
from app.same_origin import SameOriginFrontend, frontend_dist


def reader_should_start() -> bool:
    """The receipt reader runs in this process unless tests are running or RECEIPT_READER_AUTOSTART=0.

    No key is needed: Cole's fine-tuned model on Cole's PC reads first. RECEIPT_READER_API_KEY
    only adds the Haiku fallback.
    """
    if os.environ.get("PYTEST_CURRENT_TEST"):
        return False
    return os.environ.get("RECEIPT_READER_AUTOSTART", "1") != "0"


def start_receipt_reader() -> None:
    """Poll for uploaded receipts in a background thread.

    The pictures live on this service's disk, so a second Render service cannot
    see them. Its log lines show up in the backend terminal.
    """
    if not reader_should_start():
        return
    reader_dir = Path(__file__).resolve().parents[2] / "receipt-reader"
    if str(reader_dir) not in sys.path:
        sys.path.insert(0, str(reader_dir))

    def run() -> None:
        try:
            import worker
            worker.main()
        except BaseException as error:
            # The type only: connection errors can include the database URL.
            logging.getLogger("receipt-reader").error(
                "receipt reader stopped (%s)", type(error).__name__
            )

    threading.Thread(target=run, name="receipt-reader", daemon=True).start()
    logging.getLogger("receipt-reader").warning(
        "receipt reader started in the background (set RECEIPT_READER_AUTOSTART=0 to turn it off)"
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    start_receipt_reader()
    yield


app = FastAPI(
    title="Shared Expense Management API",
    version="0.1.0",
    lifespan=lifespan,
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

_dist = frontend_dist()
if _dist is not None:
    # Added last so it runs first: strip /api before the guards see the path.
    app.add_middleware(SameOriginFrontend, dist=_dist)
