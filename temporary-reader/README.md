# Temporary receipt reader

This is a stand-in. It reads receipts that are stuck at "uploaded" until the real reader is built into the backend. Delete this whole folder when that happens. Nothing else depends on it.

How it works: it checks the database every 2 seconds, reads the saved picture or PDF with a hosted model, and saves the store, date and items. The app then shows the review screen.

## Run it (Windows)

1. Start the database and the backend first, like the main README says.
2. Make sure Python 3.12 is installed (the same one the backend uses).
3. Double-click `Start_Receipt_Reader.bat`.
4. The first time, paste the API key you were given when it asks. It is saved in a `.env` file in this folder, which git ignores. Never commit it.
5. Leave the window open while you test. Close it to stop.

The first run sets up its own Python environment and installs what it needs, so it takes a minute. After that it starts right away.

If the reader was already set up before the picture cleanup was added, run this once from this folder so it gets the new packages (OpenCV and numpy):

```
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Notes

- It uses the `backend` folder next to this one, and it never changes it. It only reads the backend `.env` for the database address.
- The API key lives only in `.env` in this folder. Git ignores that file. Never commit it. The reader calls Haiku 5.5 at medium effort with thinking off. Cole is porting a local replacement, Qwen3.5-2B Q4_K_M (4-bit, LoRA, GPU) with RapidOCR on the CPU. It is not connected. He reported about 47% untuned and 95.7% on the last tuned run. Those figures are his, not a run in this folder.
- Before the model sees a photo, `preprocess.py` finds the paper, cuts away the table, flattens the tilt and levels the text (OpenCV). It works on a copy; the saved picture is never changed, and any doubt sends the original. PDFs are left alone.
- The reader keeps running after errors. Each failed receipt is marked failed and logged, and a warning shows when the same error repeats. Close the window to stop it.
- To use another backend folder, set `BACKEND_DIR` in this folder's `.env`.
- Tests (no network): `.venv\Scripts\python.exe -m pytest`
