# Sprint 10 hardening and demo setup

## Rate limits

Per client IP, per route, in a 60-second fixed window: customer login 15,
admin login 15, registration 10, receipt upload 20. Excess requests return
HTTP 429 and Retry-After (seconds). All requests count, including invalid ones.
This process-local limiter is intended for our single-worker capstone deployment;
restarts reset counters and multiple workers do not share them. Behind a proxy,
configure Uvicorn to trust forwarding headers only from that proxy; otherwise
clients may share a limit. Do not trust arbitrary X-Forwarded-For headers.

## API docs and demo data

Direct backend Swagger UI: `/api/docs` (the existing `/docs` is also retained).
The OpenAPI JSON stays at `/openapi.json`. If using a reverse proxy that strips
`/api`, verify that the docs and schema are routed to the backend.

For a fresh development/demo database, run `alembic upgrade head` then
`python seed.py` with the allowed dev database URL. The seed now writes balances,
sets display names and attributes the synthetic expenses to their payers.
It does not repair previously seeded data; use a fresh demo database.

Invalid bootstrap passwords no longer appear in the first-admin script's
validation errors. Use a new strong password for the demo account.

HTTPS and secure cookies still require deployment configuration (`COOKIE_SECURE=true`
for HTTPS; leave false only for local HTTP development). Do not commit `.env`.

## Receipt migration reconciliation

The main branch migration e4d3ab3ef590 and our b53d7e0f92a4 share four columns.
Both upgrades now add shared columns only when absent; the merge revision
f86a0b3c25d7 joins both heads and copies the singular discount into the plural
`discounts` column, retaining any existing matching values. Conflicting non-null
values cause the migration to abort instead of silently overwriting money.
The ORM supports both spellings, and receipt API requests accept both; existing
responses retain `discount`. `subtotal` remains available. Back up both databases
before upgrading. Downgrade across the merge is deliberately disabled; restore
a pre-merge backup if rollback is needed. This is a PostgreSQL migration.

## Final backend security and maintenance

- Protected customer routes require `get_current_user`; protected admin routes
  require `require_site_admin`. Public exceptions are health, documentation,
  registration/login, idempotent logout, and signed-token email confirmation.
  Route-level dependency regression coverage does not replace object-level checks.
- Validation responses omit raw input and validation context, including passwords.
- Expense amounts must fit NUMERIC(10,2).
- Changing receipt prices/charges without a new explicit reviewed total clears the
  stale total. Confirmation recomputes from current items and known adjustments.
  The frontend should fetch the receipt again after edits; send a corrected total
  when OCR adjustments are incomplete. Existing reviewed totals survive name-only edits.
- Run `python -m scripts.cleanup_receipt_pictures` daily, and
  `python -m scripts.process_recurring_expenses` daily, using the deployed backend
  working directory, virtualenv interpreter and database environment. Schedule
  these commands on the host (cron or deployment scheduler). Cleanup uses the file
  modification time as the upload age, removes unconfirmed pictures after seven
  days, preserves extracted data, and marks expired unread uploads abandoned.
  Active `reading` jobs are skipped; recover stuck OCR jobs separately. Confirmed
  manual attachments retain existing picture behavior. Missing/unsafe files are
  reported as failures rather than deleting arbitrary paths. This job does not
  sweep untracked orphan files left by a process crash.
- Production/demo HTTPS: terminate TLS at the deployment proxy, redirect HTTP to
  HTTPS, set `COOKIE_SECURE=true`, and keep HttpOnly and SameSite=Lax cookies.
  Use a strong unique `EMAIL_VERIFICATION_SECRET` and keep `.env`, database dumps
  and upload folders private. Verify HTTPS and secure Set-Cookie on the deployed
  host; local HTTP deliberately uses `COOKIE_SECURE=false`. Email delivery is
  still demo-only. No deployment or scheduler is configured by this patch.
- Manual expenses with attached receipts still use the existing linked-receipt
  edit restriction; frontend should avoid treating them as scanned assignments.
