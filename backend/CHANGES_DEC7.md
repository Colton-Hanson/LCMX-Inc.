# Backend changes, Dec 7 2026 (Cole)

Two small changes so the receipt reader starts with the backend. Nothing else in the backend changed.

1. `app/main.py`: the existing `start_receipt_reader()` (from the Render hosting work) now points at `../receipt-reader` instead of `../temporary-reader`, logs when it starts, and `reader_should_start()` no longer needs a key: it runs unless tests are running or `RECEIPT_READER_AUTOSTART=0`. If the reader stops (missing package, no `DATABASE_URL`), it logs the error type and the API keeps running. `tests/test_render_hosting.py` is updated to match (new folder name, the reader's new functions in its stand-in module, and the new start rules).
2. `requirements.txt`: adds the reader's packages (`anthropic`, `openai`, `opencv-python-headless`, `numpy`) with the same pins as `receipt-reader/requirements.txt`. Run `pip install -r requirements.txt` once.

The reader's log lines appear in the backend terminal. It claims receipts with `SELECT ... FOR UPDATE SKIP LOCKED`, so two backend processes never read the same receipt twice.
