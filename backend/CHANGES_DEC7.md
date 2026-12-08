# Backend changes, Dec 7 2026 (Cole)

Two small changes so the receipt reader starts with the backend. Nothing else in the backend changed.

1. `app/main.py`: a startup hook at the bottom runs `../receipt-reader/worker.py` in a background daemon thread. It is skipped under pytest and when `RECEIPT_READER_AUTOSTART=0`. If the reader cannot start (missing folder, missing package, no `DATABASE_URL`), it logs a warning and the API keeps running.
2. `requirements.txt`: adds the reader's packages (`anthropic`, `openai`, `opencv-python-headless`, `numpy`) with the same pins as `receipt-reader/requirements.txt`. Run `pip install -r requirements.txt` once.

The reader's log lines appear in the backend terminal. It claims receipts with `SELECT ... FOR UPDATE SKIP LOCKED`, so two backend processes never read the same receipt twice.
