"""Receipt reader worker.

Every 2 seconds it takes receipts with status "uploaded", marks them "reading",
reads the stored file, saves what it found and marks them "read" (or "failed").
Reading is done by reader.py: Cole's fine-tuned model on Cole's PC first, Haiku as the fallback.
It writes through the backend's own models, so it uses the same rules.
The backend starts it in a background thread (start_in_background); it can also run on its own.

Settings:
  VLM_BASE_URL              the fine-tuned model on Cole's PC (OpenAI-compatible /v1 address over Tailscale);
                            defaults to Cole's PC, set it empty for Haiku only
  VLM_MODEL                 optional model name sent to it (llama-server ignores it)
  RECEIPT_READER_API_KEY    optional Haiku fallback key (never printed); ANTHROPIC_API_KEY is used when unset
  RECEIPT_READER_MODEL      optional model name (default: the one set in reader.py)
  RECEIPT_READER_EFFORT     optional effort (default: medium)
  RECEIPT_READER_THINKING   optional; default disabled so the call does not think
  RECEIPT_READER_MAX_CALLS  optional cap on live calls, counted across restarts
  RECEIPT_READER_RUN_DIR    optional folder for the usage and results files (default: runs)
  BACKEND_DIR               the backend folder to use (default: the backend folder next to this one)

These settings can also go in a .env file in this folder (it is git-ignored).
"""

import json
import logging
import os
import sys
import time
from datetime import date, datetime
from pathlib import Path

sys.dont_write_bytecode = True  # no cache files inside the backend folder

from dotenv import dotenv_values, load_dotenv

# Picture cleanup is OFF: on real photos it sometimes cropped to the hand or the table and sent no
# receipt at all. The original photo reads better. preprocess.py is kept but not used.
# from preprocess import prepare_for_reader
from reader import ReaderError, make_client, make_vlm_client, read_receipt_with_source, to_backend

POLL_SECONDS = 2
HERE = Path(__file__).resolve().parent
load_dotenv(HERE / ".env")  # the API key can live here; real environment settings win
RUNS = Path(os.environ.get("RECEIPT_READER_RUN_DIR", str(HERE / "runs"))).resolve()  # one folder per test run
USAGE_FILE = RUNS / "usage.jsonl"      # one line per live call: ids, tokens, stop reason
RESULTS_FILE = RUNS / "results.jsonl"  # what the reader found, for scoring
BACKEND_DIR = Path(os.environ.get("BACKEND_DIR", str(HERE.parent / "backend"))).resolve()
WARN_AFTER_SAME_ERRORS = 3  # only a warning in the log, the worker keeps going

log = logging.getLogger("reader")


class BudgetSpent(ReaderError):
    """The live call cap was reached."""


class CountingClient:
    """Wraps the API client: counts calls, refuses calls past the cap, writes token usage."""

    def __init__(self, client, max_calls):
        self.client = client.with_options(max_retries=0)  # every request counts once
        self.max_calls = max_calls
        self.receipt_id = None
        self.attempt = 0
        self.last_error = None
        self.same_error = 0
        self.messages = self
        self.calls = 0
        if USAGE_FILE.exists():
            self.calls = sum(1 for _ in USAGE_FILE.open(encoding="utf-8"))

    def create(self, **request):
        return self._counted(lambda: self.client.messages.create(**request))

    def stream(self, **request):
        """Same counting for the streaming call the reader uses; get_final_message() makes the live call."""
        return CountedStream(self, request)

    def _counted(self, make_call):
        if self.max_calls is not None and self.calls >= self.max_calls:
            raise BudgetSpent("live call cap reached")
        self.calls += 1
        self.attempt += 1
        row = {"receipt_id": self.receipt_id, "attempt": self.attempt, "call": self.calls, "at": datetime.now().isoformat(timespec="seconds")}
        started = time.monotonic()
        try:
            response = make_call()
        except Exception as error:
            row["seconds"] = round(time.monotonic() - started, 2)
            row["error"] = type(error).__name__
            self._write(row)
            name = type(error).__name__
            self.same_error = self.same_error + 1 if name == self.last_error else 1
            self.last_error = name
            if self.same_error >= WARN_AFTER_SAME_ERRORS:
                log.warning("the same API error (%s) has now happened %s times in a row; still running", name, self.same_error)
            raise
        self.last_error = None
        self.same_error = 0
        usage = response.usage
        row.update({
            "seconds": round(time.monotonic() - started, 2),
            "model": response.model,
            "stop_reason": response.stop_reason,
            "input_tokens": usage.input_tokens,
            "output_tokens": usage.output_tokens,
            "cache_read_input_tokens": getattr(usage, "cache_read_input_tokens", 0) or 0,
            "cache_creation_input_tokens": getattr(usage, "cache_creation_input_tokens", 0) or 0,
        })
        self._write(row)
        return response

    @staticmethod
    def _write(row):
        RUNS.mkdir(exist_ok=True)
        with USAGE_FILE.open("a", encoding="utf-8") as out:
            out.write(json.dumps(row) + "\n")


class CountedStream:
    """Looks like the SDK's stream helper: use it in a with block and call get_final_message()."""

    def __init__(self, owner, request):
        self.owner = owner
        self.request = request

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def get_final_message(self):
        def call():
            with self.owner.client.messages.stream(**self.request) as stream:
                return stream.get_final_message()

        return self.owner._counted(call)


def upload_dir():
    # same rule as the backend's receipts.py
    return Path(os.environ.get("RECEIPT_UPLOAD_DIR", str(BACKEND_DIR / "uploads" / "receipts"))).resolve()


def load_backend():
    """Imports the backend models and opens the same database, without printing the address."""
    url = dotenv_values(BACKEND_DIR / ".env").get("DATABASE_URL")
    if not url:
        raise SystemExit("DATABASE_URL is missing from the backend .env file")
    sys.path.insert(0, str(BACKEND_DIR))
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    import models  # type: ignore  (it lives in the backend folder, which is added to the path just above)

    return models, sessionmaker(bind=create_engine(url, pool_pre_ping=True))  # replaces dead connections


def stored_file(file_path):
    """The receipt's file, only if it is inside the upload folder."""
    if not file_path:
        raise ReaderError("no stored file")
    path = Path(file_path).resolve()
    if path.parent != upload_dir() or not path.is_file():
        raise ReaderError("stored file is missing or outside the upload folder")
    return path.read_bytes()


def claim_next(models, Session):
    """Moves one uploaded receipt to reading. Returns its id or None."""
    with Session() as db:
        receipt = (
            db.query(models.Receipt)
            .filter(models.Receipt.status == "uploaded")
            .order_by(models.Receipt.id)
            .with_for_update(skip_locked=True)
            .first()
        )
        if receipt is None:
            return None
        receipt.status = "reading"
        db.commit()
        log.info("receipt %s: uploaded -> reading", receipt.id)
        return receipt.id


def save_result(models, Session, receipt_id, found):
    """Writes store, date and items, then marks the receipt read.

    Skips the write if the row is no longer "reading", so a second worker cannot
    save over a receipt someone else already finished.
    """
    stored = to_backend(found)
    with Session() as db:
        receipt = db.get(models.Receipt, receipt_id, with_for_update=True)
        if receipt is None or receipt.status != "reading":
            log.info("receipt %s: changed while reading, skipped", receipt_id)
            return
        receipt.store = stored["store"]
        receipt.store_location = stored["store_location"]
        receipt.receipt_date = date.fromisoformat(stored["receipt_date"]) if stored["receipt_date"] else None
        for position, line in enumerate(stored["items"]):
            item = models.Item(position=position, **line)
            db.add(item)
            db.flush()
            db.add(models.Receipt_Item(receipt_id=receipt_id, item_id=item.id))
        # Receipt amounts, so the review screen and mini receipt show the real total.
        for field in ("subtotal", "tax", "tip", "fees", "discounts", "total"):
            setattr(receipt, field, stored[field])
        receipt.status = "read"
        db.commit()
        log.info("receipt %s: reading -> read (%s items)", receipt_id, len(stored["items"]))


def mark_failed(models, Session, receipt_id, error):
    """Marks a still-reading receipt failed. A row that already moved on is left alone."""
    with Session() as db:
        receipt = db.get(models.Receipt, receipt_id, with_for_update=True)
        if receipt is not None and receipt.status == "reading":
            receipt.status = "failed"
            db.commit()
    # A ReaderError message is our own plain text (never a key), so it is shown; other errors show their type only.
    reason = f"ReaderError: {error}" if isinstance(error, ReaderError) else type(error).__name__
    log.info("receipt %s: reading -> failed (%s)", receipt_id, reason)


def record(receipt_id, seconds, found=None, error=None, served_by=None):
    """Appends one local result line so a run can be scored later. The API key is never written."""
    RUNS.mkdir(exist_ok=True)
    row = {"receipt_id": receipt_id, "seconds": seconds, "served_by": served_by, "found": found, "error": error}
    with RESULTS_FILE.open("a", encoding="utf-8") as out:
        out.write(json.dumps(row) + "\n")


def handle(models, Session, client, receipt_id, vlm=None):
    """Reads one claimed receipt. Any failure becomes status failed. The worker keeps running until it is closed."""
    with Session() as db:
        receipt = db.get(models.Receipt, receipt_id)
        file_type = receipt.file_type
        file_path = receipt.file_path
    if client is not None:  # None when no Anthropic key is configured (primary VLM only)
        client.receipt_id = receipt_id
        client.attempt = 0
    started = time.monotonic()
    spent = lambda: round(time.monotonic() - started, 2)  # noqa: E731
    try:
        data = stored_file(file_path)
        # data, file_type = prepare_for_reader(data, file_type)  # cleanup off, see the note at the imports
        found, served_by = read_receipt_with_source(data, file_type, client=client, vlm=vlm)
        save_result(models, Session, receipt_id, found)
        record(receipt_id, spent(), found=found, served_by=served_by)
        log.info("receipt %s: read by %s in %s seconds", receipt_id, served_by, spent())
    except Exception as error:  # any problem ends as failed; mark_failed logs why, never a key
        mark_failed(models, Session, receipt_id, error)
        record(receipt_id, spent(), error=type(error).__name__)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    cap = os.environ.get("RECEIPT_READER_MAX_CALLS")
    if not os.environ.get("RECEIPT_READER_API_KEY") and os.environ.get("ANTHROPIC_API_KEY"):
        os.environ["RECEIPT_READER_API_KEY"] = os.environ["ANTHROPIC_API_KEY"]  # fallback key, never printed
    # The Anthropic key is optional. Without it there is no Haiku fallback, and a receipt the primary
    # VLM cannot read is marked failed with a clear message instead of stopping the worker.
    if os.environ.get("RECEIPT_READER_API_KEY"):
        client = CountingClient(make_client(), int(cap) if cap else None)
    else:
        client = None
        log.info("no Anthropic key set: the Haiku fallback is off, only the primary VLM reads receipts")
    from sqlalchemy.exc import OperationalError

    vlm = make_vlm_client()  # None only when VLM_BASE_URL is set empty: Haiku only, as before
    if vlm is None:
        log.info("VLM_BASE_URL is empty: every receipt goes to Haiku")
    else:
        log.info("primary VLM: %s (%s)", vlm.base_url, "Haiku is the fallback" if client else "no fallback")
    if vlm is None and client is None:
        log.info("warning: no primary VLM and no Anthropic key, so every receipt will be marked failed")
    models, Session = load_backend()
    calls = client.calls if client else 0
    log.info("watching for uploaded receipts every %s seconds (%s live Haiku calls so far)", POLL_SECONDS, calls)
    while True:
        try:
            receipt_id = claim_next(models, Session)
        except OperationalError:  # the database dropped the connection, try again
            log.info("database connection lost, trying again")
            time.sleep(POLL_SECONDS)
            continue
        if receipt_id is None:
            time.sleep(POLL_SECONDS)
            continue
        handle(models, Session, client, receipt_id, vlm)


def start_in_background():
    """Runs main() in a daemon thread, so the backend can start the reader together with itself.

    The thread dies with the backend process. Any startup problem (for example no DATABASE_URL)
    is logged and never stops the backend.
    """
    import threading

    def run():
        try:
            main()
        except BaseException as error:  # SystemExit included: the backend keeps running without the reader
            log.warning("receipt reader stopped: %s", error if isinstance(error, (SystemExit, ReaderError)) else type(error).__name__)

    thread = threading.Thread(target=run, name="receipt-reader", daemon=True)
    thread.start()
    return thread


if __name__ == "__main__":
    main()
