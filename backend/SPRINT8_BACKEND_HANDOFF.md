# Sprint 8 backend handoff

## Status and setup

Backend tasks It8-7 through It8-11 are implemented. The latest tested migration head is `f86a0b3c25d7`. From `backend/`, activate the virtual environment, install the existing requirements, configure `.env` locally, and run `alembic upgrade head`. The PostgreSQL integration tests use a separate database named `shared_expense_sprint4_test`; create and migrate it too. Run `python -m pytest -q` before merging. Do not commit `.env`, passwords, local databases, uploads, or virtual environments.

Use the existing frontend `/api` proxy; paths below are backend paths. Send money as decimal strings, dates as `YYYY-MM-DD`, and months as `YYYY-MM`. All customer endpoints require an authenticated customer; group routes also enforce membership.

## 1. Expenses, receipt linkage and rounding (It8-7 / Sprint 7 follow-up)

- `POST /expenses` and `PUT /expenses/{id}` accept optional `category` (custom text up to 30 characters, normalized to lowercase and whitespace; null for uncategorized). The receipt confirm route accepts it too.
- `GET /groups/{id}/expenses` and expense details inside `GET /balances` expose `id` (expense ID), `receipt_id` (nullable), `is_receipt_linked`, `created_by` (nullable for historical expenses), `can_edit` and `can_delete`. Use `receipt_id` to open the receipt, not the expense ID. Keep expense description, group name, receipt store and item names separate.
- Current edit/delete policy is **group admins only**, pending explicit team agreement. Follow the server's permission flags. Do not assume the payer or creator has edit rights yet.
- Automatic expense and receipt item rounding prioritizes the creator if participating; explicit custom amounts remain unchanged.

## 2. Budgets (It8-7)

| Method | Path |
|---|---|
| GET | `/groups/{group_id}/budgets/{YYYY-MM}` |
| PUT | `/groups/{group_id}/budgets/{YYYY-MM}/goals/{category}` |
| GET | `/budgets/me/{YYYY-MM}` |
| PUT | `/budgets/me/{YYYY-MM}/goals/{category}` |

PUT body: `{"limit_amount":"250.00","effective_on":"2026-12-04","per_person":false}`. Set `per_person:true` for a group goal that applies to each member. `overall` is a reserved goal name. Group admins write goals; accepted members read them. Personal goals belong to the signed-in user. GET accepts optional `as_of=YYYY-MM-DD`. Use the returned goal progress, remaining amount and over-budget flags, including `member_progress` for per-person goals. Personal spending uses allocated shares. Goal revisions are forward-effective, and budgets never block an expense. See [budget policy](SPRINT8_BUDGET_POLICY.md).

## 3. Analysis (It8-8)

`GET /groups/{group_id}/analysis?start_month=2026-12` returns one month. Use `end_month` for an inclusive month range, or use both `start_date` and `end_date` instead (not combined with month parameters). Maximum 12 calendar months. The response contains `total`, `category_totals`, `months`, `expense_count`, `start_date`, `end_date`, `member_metrics`, and `store_metrics`.

Each member metric includes `user_id`, `name`, `paid_amount`, `share_amount`, `paid_percentage`, `share_percentage`, `configured_percentage`. Percentages are percentage points, not basis points, and may be null if no spending or no valid configured split. Each store metric contains `store`, `visits`, `total`, `average_spend`. Store visits count confirmed linked receipts; the ledger date controls inclusion. The configured split is the current group default. Empty ranges return zero totals and empty store metrics rather than errors.

## 4. Recurring expenses (It8-9)

Add `due_date` and `repeats_monthly:true` to the normal expense creation payload. The first entry is saved immediately; the due date anchors the monthly schedule. Expense lists include `next_due_date` and `recurrence_source_id`. Set `repeats_monthly:false` on an authorized edit to stop future occurrences. Run `python -m scripts.process_recurring_expenses` daily from the backend directory on the deployment host (or manually for the demo). The API does not schedule it automatically. The job is repeat-safe and catches up missed months. See [recurring handoff](SPRINT8_RECURRING_HANDOFF.md).

## 5. Receipt amounts and editing (Sprint 7 follow-up)

`GET /receipts/{id}` returns nullable `subtotal`, `tax`, `tip`, `fees`, `discount`, `total`. The reader can persist these on the Receipt model, and the review UI can supply them in `PUT /receipts/{id}/items` or `POST /receipts/{id}/confirm`. Send positive discounts; omit to preserve old values, send null to clear. The reviewed final total is authoritative when supplied. Adjustments are allocated proportionally to assigned items. For backend even splitting send `member_ids` instead of explicit `shares` on an item assignment. See [receipt accounting](SPRINT8_RECEIPT_AMOUNTS_HANDOFF.md).

For an already confirmed scanned receipt:

- `GET /receipts/{receipt_id}/confirmed` loads the editable payload and saved item assignments (group admin only).
- `PUT /receipts/{receipt_id}/confirmed` saves the edited payload atomically, preserves the expense ID and recalculates balances. Omit removed items; omit ID for new items. Use explicit shares or member IDs. Do not use the normal expense PUT or draft item PUT for a confirmed receipt.
- `DELETE /expenses/{expense_id}` now accepts receipt-linked expenses. It reverses balances, detaches the receipt and retains extracted items.
- Confirmation attempts to delete the uploaded picture, not the extracted data. If filesystem cleanup fails, the save remains successful and the cleanup failure is logged. The manual attachment workflow is unchanged.

See [confirmed receipt handoff](SPRINT8_CONFIRMED_RECEIPT_HANDOFF.md) for payload details.

## 6. Activity and notifications (It8-10)

| Method | Path | Notes |
|---|---|---|
| GET | `/activity` | Existing feed plus new event metadata |
| GET | `/notifications` | Current user's notifications only |
| GET | `/notifications/unread-count` | `{"unread_count":2}` |
| PUT | `/notifications/{id}/read` | Mark one notification read |
| PUT | `/notifications/read-all` | Mark all of the user's notifications read |

Use `activity_id` for persistent feed keys and notification `id` for read actions. Notification `resource_id` identifies the linked expense or settlement if present. Membership events may have null amount. Notification preferences suppress notifications, not activity; actors do not notify themselves. Older expenses and settlements appear in history without creating historical notifications. See [activity handoff](SPRINT8_ACTIVITY_HANDOFF.md).

## 7. Site administration (It8-11)

Separate site-admin accounts are not group administrators or customer accounts. Bootstrap the first administrator with `python -m scripts.make_site_admin staff@example.com` (enter a new strong password locally). Admin sessions use the existing HttpOnly browser cookie name but a separate token table; admin login replaces the browser's customer cookie. Use `/admin/me`, not `/auth/me`, for the admin UI.

| Method | Path |
|---|---|
| POST | `/admin/login` |
| GET | `/admin/me` |
| GET | `/admin/summary` |
| GET | `/admin/access-log` |
| GET / POST | `/admin/users` |
| DELETE | `/admin/users/{id}` |
| POST | `/admin/logout` |

Grant accepts email and password; revoke deactivates the admin and invalidates their sessions. The last active admin cannot be revoked. Only aggregate operational metrics and administrator accounts are visible; private customer data is blocked and denied attempts are logged. `flagged_issues` is a placeholder. See [admin handoff](SPRINT8_ADMIN_HANDOFF.md).

## 8. Integration and demo checklist

- [ ] Cole updates category and recurrence controls, budget and analysis views, activity/notification UI and confirmed receipt editing.
- [ ] Cole's reader writes the receipt-wide amounts and the team confirms how it starts after upload; automatic invocation of the new reader is not part of this backend change.
- [ ] Admin frontend uses the separate login and session endpoints, and verifies blocked customer paths.
- [ ] Demo: add a manual expense, split an odd cent, scan and confirm a receipt including tax/tip, edit and delete the confirmed expense, view balances, set a budget and exceed it, view analysis, process a recurring bill twice, read notifications, and sign in separately as admin.
- [ ] Configure the recurrence command on the deployment host and agree on the final edit/delete policy.
- [ ] Reconcile database branches with Mick before merging; do not blindly apply parallel migrations that change the same tables. Confirm one Alembic head and rerun the PostgreSQL suite after integration.

Deferred/not verified: frontend browser integration against these new endpoints, new OCR integration, settlement undo, flagged-issue management, and final Sprint 10 deployment/security checks. The group/store/item display issue still needs frontend verification.

## 9. Test traceability

The old `test_sprint8_pending.py` file consisted of five unconditional skipped failure placeholders. It is superseded by these actual tests (not merely unskipped):

| Placeholder | Replacement |
|---|---|
| Budget overrun | `test_it8_budget_api.py::test_exceeded_budget_never_blocks_expense` |
| Mid-month edits | `test_it8_budget_api.py::test_revisions_preserve_history_and_are_forward_effective`, `test_edits_cannot_be_backdated` |
| Analysis range and empty state | `test_it8_analysis_api.py::test_analysis_empty_invalid_and_private`, `test_analysis_metrics_and_date_range` |
| Recurrence once per month | `test_it8_recurring_api.py::test_recurring_catchup_and_no_duplicates` |
| Private notifications | `test_it8_notifications.py::test_expense_activity_and_notifications`, `test_membership_invitation_and_removal_notifications` |

The last user-run PostgreSQL suite before closeout was 337 passed, 5 skipped, 0 failed. With only these redundant placeholders removed, expect 337 passed and zero skips. The Starlette TestClient deprecation warning remains nonblocking.

## Sprint 10 hardening

See [SPRINT10_HARDENING.md](SPRINT10_HARDENING.md) for security, deployment, migration reconciliation and maintenance instructions. Final regression: 360 passed, 0 failed, 0 skipped.
