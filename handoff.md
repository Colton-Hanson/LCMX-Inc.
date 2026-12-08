# Handoff — Shared Expense Management Tool
*Generated: December 2, 2026, 2:35 PM CT*

## Session goal
Add Activity and site-admin login, dashboard, and access denied, plus privacy tests and close-out docs. Leave budgets, analysis, recurring bills, and notifications unbuilt. Do not invent hours or choose Dec 2 versus Dec 7.

## Status
**Completed:** Uncommitted on local `main` (HEAD `f658e67`, not pushed). `GET /activity` and `ActivityPage.jsx`. Tables `site_admins` and `admin_access_log` (Alembic `a8c0e1d2f3b4`, applied to `shared_expense_dev`). `POST /admin/login`, `GET /admin/summary`, `GET /admin/access-log`, and `admin_boundary.py`. `GET /users` deleted (404). `RequireAuth` sends 403 to `/admin/denied`. Tests: `test_activity.py`, `test_admin_boundary.py`. Five skips stay in `test_sprint8_pending.py`. Docs updated. Local results: backend 267 passed and 5 skipped, frontend 587, reader 32. Stretch is no-go.
**In progress:** None.
**Next action:** Wait for pasted hours and a Dec 2 versus Dec 7 choice. Commit only if asked. Do not push. Do not commit `.cursor/`.

## Key decisions
- Activity queries expenses (payer or split) and settlements (payer or recipient), newest first. Membership removals are not stored.
- Admin is a separate table and the same session cookie. Failure text is `Invalid email or password.` Counts: `uptime_seconds`, `denied_attempts`, `total_users`, `flagged_issues` (always 0).
- First staff row, from `backend/`: `python -m scripts.make_site_admin person@example.com`.
- Cole, Mick, and Lukas stay unsigned. Architecture stays Draft.

## Tried and abandoned
- A zero-wait pytest and Vitest aborted empty. Re-ran with a long wait. The Alembic head pin is now `a8c0e1d2f3b4`.
- Port 8000 was old system Python and still served `GET /users`. Replaced with the backend venv uvicorn.

## Critical context
- Repo `C:\Users\amcki\Downloads\LCMX-Inc`. Remote `Colton-Hanson/LCMX-Inc`. Postgres: `docker compose` service `db`, port 5432, database `shared_expense_dev`. Frontend `http://127.0.0.1:5173` proxies `/api`.
- Reader: Cole's fine-tuned model on Cole's PC (llama-server over Tailscale) first; Haiku `claude-haiku-5-5` (effort medium, thinking disabled) as the fallback. The optional Haiku key is only in Cole's gitignored `receipt-reader/.env`. Do not print it.
- Passwords need 8 characters, a capital, and a symbol. A shortcut is marked `ponytail:`.

## Open questions
- Hours were not pasted. Team-effort section 5 stays blank. Planning capacity hours are untouched. R-8 (Charter Dec 2 versus plan Dec 7) stays open.
- Rate limiting, 7-day receipt cleanup, and granting other admins are not built. Expense edit and delete is still group-admin-only.

## Resume instruction
Continue from the uncommitted Dec 2 work on local main. Do not rebuild activity or admin. Start by reading `handoff.md`. If hours or a delivery date are pasted, write only those sections. Otherwise wait for a commit or push request.
