# Handoff — LCMX-Inc shared expenses
*Generated: December 7, 2026, 4:40 PM CT*

## Session goal
Add in-app notification popups, then prepare one Render service with Postgres and the Haiku reader. No commit or push. Cole's Qwen stays out.

## Status
**Completed:** Uncommitted on `main` (pulled `87afcb2`). Popups poll `GET /notifications` every 15s, skip the first load, then show at most 3 ("N more are in the bell"). Dismiss does not mark read. `backend/app/db/url.py` rewrites `postgres://` and `postgresql://` to `postgresql+psycopg://` and escapes `%` for Alembic. `SameOriginFrontend` serves `frontend/dist` and strips `/api` except `/api/docs`. The reader starts only when `RECEIPT_READER_API_KEY` is set outside pytest. `worker.load_backend` prefers env `DATABASE_URL`. Alembic head is `f86a0b3c25d7`.
**In progress:** None in code.
**Next action:** User commits the files below, pushes `main`, then creates Render Postgres `shared_expense_dev` and one Python web service.

## Key decisions
- One service: receipt files are on its disk, and the SameSite=lax cookie needs the site and `/api` on one origin.
- Haiku runs in-process from `temporary-reader/`. Render has no GPU, so Qwen stays on Cole's laptop.
- `Accept: text/html` gets `index.html`. Other callers still hit routes such as `GET /balances`. `/health`, `/docs`, and `/openapi.json` stay on the API.
- Do not load `temporary-reader/.env` in the web process. It holds the key. Log only the exception type. Seed scripts allow only `shared_expense_dev` or `shared_expense_seed_test`.

## Tried and abandoned
- Full-app fake timers hung. The old API 500'd until Alembic created `admin_sessions`.

## Critical context
- Repo `C:\Users\amcki\Downloads\LCMX-Inc`, remote `Colton-Hanson/LCMX-Inc`, branch `main`. Do not commit `.env`, the reader key, or `.cursor/`.
- Uncommitted: notification bell, toasts, `useLiveNotifications.js`, `notificationText.js`, settings, `topbar.css`, two frontend tests; `backend/app/db/url.py`, `session.py`, `alembic/env.py`, `same_origin.py`, `main.py`, `tests/test_render_hosting.py`; `temporary-reader/worker.py`.
- Render build: install backend and temporary-reader requirements, then `npm ci` and `npm run build` in `frontend`. Start: `cd backend && alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Env: internal `DATABASE_URL`, `COOKIE_SECURE=true`, long `EMAIL_VERIFICATION_SECRET`, `RECEIPT_READER_API_KEY`. Disk `/var/data`, `RECEIPT_UPLOAD_DIR=/var/data/receipts`, at least 1 GB RAM. Then once, in `backend`: `python seed_monthly_report.py`. Prove with Alice and a receipt that reaches review.
- Popup class is `notice-popups` (bottom under 900px). Bob's seed opts out of expense and settlement notices.

## Open questions
- `receiptPort` and `receiptReview` fail because the expenses mock leaves `getBalances()` undefined. Leave it unless asked.

## Resume instruction
Do not rebuild this work or commit unless asked. Start by reading `handoff.md`. On a deploy request, follow the Render steps above.
