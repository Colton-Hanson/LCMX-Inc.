# Handoff — LCMX-Inc (Shared Expense Management Tool)
*Generated: Dec 8, 2026, 1:33 PM CT*

## Session goal
Ship the Dec 7 demo on https://shared-expense-management-tool.onrender.com (one web service, Postgres, Cole's reader), update docs, and say which pull requests can close. Repo `Colton-Hanson/LCMX-Inc`.

## Status
**Completed:** Reader merge `f64e1ee` is on `main` and was pushed. Docs through `f6d589c` are version 2.3 and name the live URL. Local `main` fast-forwarded to `440801b` (`Jira.csv` only; no key or database URL in that file). Secret check: no API keys, private keys, or Render hostnames in git history. `backend/.env` and `receipt-reader/.env` are gitignored and were never committed.  
**In progress:** Local commit `ac8c500` replaces the localhost Postgres password in `db_starter_old/SETUP.md`, `alembic.ini`, and `seed.py` with `YOUR_PASSWORD`, and adds a root `.gitignore` for `.env` and `temporary-reader/`. Not pushed. That password is still in older commits on `origin/main`.  
**Next action:** Leave pull request **#24** open (`docs/dec7-followups`, tip `b8f1e50` is not in `main`). Do not force-push a history rewrite unless explicitly asked.

## Key decisions
- One Python service serves `frontend/dist` and `/api`. Start runs `alembic upgrade head`, then uvicorn on `$PORT`. Build installs `receipt-reader/requirements.txt` and builds the frontend.
- `RECEIPT_READER_API_KEY` is optional. Primary VLM is `https://coltonspc.tail13e8fe.ts.net/v1`. No key means a miss is marked failed. Live host has no key. Free plan: no shell or disk, leave `RECEIPT_UPLOAD_DIR` unset, set `COOKIE_SECURE=true`.
- Out of scope: password reset, account deletion, comments, reactions, spending advice, extra group admins, scheduled jobs. `gh` as `xandermckie` 404s; use `refs/pull/N/head`.

## Tried and abandoned
- Render's internal database host fails off Render. Use the external URL, quoted, then clear `DATABASE_URL`. Keep it out of `backend/.env`.
- `backend/seed_monthly_report.py` (one transaction; database `shared_expense_dev` or `shared_expense_seed_test`) died mid balance update. Nothing committed. Avoid `--refresh`.
- Local receipt tests need `alembic upgrade head` (`expenses.created_by`, head `f86a0b3c25d7`). Reader pytest missed `openai` and `cv2` in this venv.

## Critical context
- #24 still adds: bell name uses the raw count while the badge shows `99+` (`NotificationsBell.jsx` ~38); Make admin is `Make ${email} the admin` (`GroupSettingsPage.jsx` ~167) and omits the visible words; Dec 7 npm/pip audit; `userguide-images/` 15–24.
- `backend/app/main.py` `reader_should_start()` starts `receipt-reader` unless pytest or `RECEIPT_READER_AUTOSTART=0`.
- Never `git add temporary-reader/`. Root `.gitignore` now ignores it and every `.env`. Its `.env` still has a real Anthropic key; rotate that key. Rotate the Render Postgres password; it was pasted in chat, not committed. Never print either. The old starter password remains reachable by commit SHA until a history rewrite.

## Open questions
- Can Render reach Cole's Tailscale URL from a device off Tailscale? Live JPEG read, `COOKIE_SECURE`, and the build command were not checked here.

## Resume instruction
Leave #24 open, or merge `b8f1e50` only after reviewing the bell and Make admin names, audits, and screenshots. `ac8c500` is local only; push it only when asked. A full purge of the old starter password needs a history rewrite and a force-push of `main`, which still needs an explicit yes. Start by reading `handoff.md` and `git status`.
