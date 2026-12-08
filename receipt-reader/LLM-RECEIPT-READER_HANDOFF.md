# LLM Receipt Reader: handoff

Owner: Cole. Folder: `receipt-reader/` (renamed from `temporary-reader/`).

## What it does

When a receipt is uploaded, it sits at `uploaded`. The reader picks it up within about 2 seconds, reads the picture, saves the store, date, items and amounts, and sets it to `read` (the review screen opens) or `failed`.

## The flow

```
upload -> "uploaded" -> worker claims it -> "reading"
   1. Primary: Cole's fine-tuned vision model (llama-server on Cole's PC, over Tailscale)
        photo shrunk to 1536 px (tall receipts) / 1280 px (others)
        pass 1 at temperature 0.0 -> checks pass? done
        pass 2 at temperature 0.2 -> checks pass? done
   2. Fallback: Haiku 5.5 (only if Cole's PC is off/unreachable, times out, or gave 2 bad replies)
        one try + one retry
   3. check_reply: JSON shape + "lines add up to the total" check, for both models
-> "read" (saved) or "failed"
```

- Cole's PC is the primary reader. If it is off, the connect attempt gives up after 2 seconds and Haiku takes over. A slow read gets up to 90 seconds.
- PDFs skip the primary (llama-server only takes pictures) and go straight to Haiku.
- The log line for each receipt says who read it: `primary VLM`, `Haiku fallback`, or `Haiku`. `runs/results.jsonl` records it as `served_by`.

## Running it

Nothing extra to start. The backend runs the reader in a background thread when `uvicorn app.main:app` starts. Look for `receipt reader started in the background` in the backend console.

- First time only, from `backend/` with its venv active: `pip install -r requirements.txt` (it now includes the reader's packages).
- Its log lines (which receipt, who read it, or why it failed) appear in the backend terminal.
- To turn the auto-start off: set `RECEIPT_READER_AUTOSTART=0` for the backend.
- Receipts are claimed with `FOR UPDATE SKIP LOCKED`, so a receipt is never read twice.

## Settings (`receipt-reader/.env`, git-ignored; see `.env.example`)

| Setting | Needed? | What it does |
|---|---|---|
| `VLM_BASE_URL` | No | Cole's PC. Defaults to `https://coltonspc.tail13e8fe.ts.net/v1`. Set it empty to use Haiku only. |
| `RECEIPT_READER_API_KEY` (or `ANTHROPIC_API_KEY`) | No | The Haiku fallback key, read from the `receipt-reader/.env` of the machine running the backend. Only Cole's machine and the live Render service have one; nobody else needs to add it. Without it, a receipt Cole's PC cannot read is marked `failed` with a clear log message. Never commit a real key. |
| `RECEIPT_READER_AUTOSTART` | No | Backend setting. `0` stops the backend from starting the reader. |

## Files

- `reader.py`: the flow above (`read_receipt_with_source`), the prompts, image shrinking, and `check_reply`.
  - `PROMPT` is the prompt Cole's model was trained on; it is sent unchanged plus `OCR text: (none)`.
  - `HAIKU_RULES` are extra rules only Haiku gets (multi-buy deals, sale prices, savings lines, card slips).
- `worker.py`: polls the database, calls the reader, saves results, logs who served each receipt. The backend runs its `main()` in a background thread.
- `preprocess.py`: old photo crop/straighten step. Turned off (it sometimes cropped to a hand or the table). Kept, not used.
- `backend/app/main.py`: `start_receipt_reader()` (started from the app's lifespan) runs the reader thread; `reader_should_start()` decides when. `backend/CHANGES_DEC7.md` describes the backend side.
- **Render (live app):** the backend starts the reader there too. If Render cannot reach Cole's PC, every receipt is read by the Haiku fallback with the key set on the Render service. Render's build command must install `receipt-reader/requirements.txt` (it used to say `temporary-reader`).

## Tests

- `receipt-reader/`: `.venv\Scripts\python.exe -m pytest` (54 tests, no network; the fallback paths are tested with fake clients).
- `backend/`: `pytest` (375 passed).
- Live checks done: one receipt read by Cole's PC over Tailscale, and the same receipt read by the Haiku fallback with Cole's PC simulated offline.

## Note

A very long receipt (more than 50 lines) or one photographed from far away will not read on any LLM.
