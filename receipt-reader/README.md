# Receipt reader

Reads receipts that are stuck at "uploaded": it checks the database every 2 seconds, reads the saved picture or PDF, and saves the store, date, items and amounts. The app then shows the review screen.

## How it reads

1. **Primary:** Cole's fine-tuned model on llama-server, through its OpenAI-compatible API at `VLM_BASE_URL` (default `https://coltonspc.tail13e8fe.ts.net/v1`, over Tailscale). The picture is shrunk first (longest side 1536 px for tall receipts, 1280 px otherwise) so a 12 MP phone photo fits the model's context. Pass 1 runs at temperature 0.0; if the reply fails the checks, pass 2 runs at 0.2. It gets the original prompt only, plus `OCR text: (none)`, the shape it was trained on.
2. **Fallback:** Haiku 5.5 (medium effort, thinking off, no temperature), used when the primary is unreachable (2 s connect limit, 90 s read limit, no retries) or gives two bad replies. Haiku also gets the extra rules in `HAIKU_RULES` (multi-buy deals, sale prices, savings lines, card slips). PDFs always go to Haiku.

Every receipt's log line says who read it ("primary VLM", "Haiku fallback" or "Haiku"), and `runs/results.jsonl` records it as `served_by`.

## Run it

**Nothing to do:** the backend starts the reader in a background thread when it starts (`backend/app/main.py`). Set `RECEIPT_READER_AUTOSTART=0` for the backend to turn that off.

Its log lines appear in the backend terminal. The backend's `requirements.txt` includes the packages it needs.

## Settings (`.env` in this folder, git-ignored; `.env.example` lists them)

- `RECEIPT_READER_API_KEY` (or `ANTHROPIC_API_KEY`): optional; only Cole's machine has one, so nobody else needs to add it. Without a key there is no Haiku fallback, and a receipt the primary cannot read is marked failed with a clear message in the log. Never commit a real key.
- `VLM_BASE_URL`: the primary model's address. Set it empty to use Haiku only.
- `VLM_MODEL`: optional name sent to the primary (llama-server ignores it).
- `RECEIPT_READER_MODEL`, `RECEIPT_READER_EFFORT`, `RECEIPT_READER_THINKING`, `RECEIPT_READER_MAX_CALLS`, `BACKEND_DIR`: Haiku settings, call cap and backend folder.

## Notes

- Picture cleanup (`preprocess.py`) is turned off. On real photos it sometimes cropped to the hand or the table instead of the receipt. The file is kept but not used.
- It uses the `backend` folder next to this one and never changes it. It only reads the backend `.env` for the database address.
- The reader keeps running after errors. Each failed receipt is marked failed and logged.
- Tests (no network): `.venv\Scripts\python.exe -m pytest`
