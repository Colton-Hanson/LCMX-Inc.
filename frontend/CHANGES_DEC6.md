# Backend changes, Dec 6

Small changes only. Each one lists the file, what changed, why, and how to test it.

## 1. Edit rule: the person who made the expense, or a group admin (scanned expenses included)

- Files: `backend/app/api/routes/expense_mutations.py`, `backend/app/api/routes/expenses.py`,
  `backend/app/api/routes/receipt_confirmation.py`
- What:
  - `PUT /expenses/{id}` is allowed for the person who added the expense (`created_by`) or a group admin.
    `DELETE /expenses/{id}` stays group-admin only.
  - `can_edit` on `GET /groups/{id}/expenses` and `GET /balances` rows is now `admin OR created_by == you` for EVERY
    expense, scanned (receipt-linked) ones too. `can_delete` is unchanged (admin only).
  - `GET /receipts/{id}/confirmed` and `PUT /receipts/{id}/confirmed` (how a scanned expense is edited) were
    admin-only. They now also allow the creator of the linked expense (`expense.created_by == you`). The 409s
    (receipt not confirmed / expense unavailable) and the atomic edit are unchanged; a member who is neither
    creator nor admin still gets 403 (checked before the 409s, so nothing leaks).
  - The existing 409 on `PUT /expenses/{id}` for a receipt-linked expense is unchanged.
- Why: the team's decision (Dec 6): the person who made an expense and a group admin can edit any expense. Without the
  `receipt_confirmation.py` change, the creator's Edit button on a scanned expense would lead to a 403.
- Tests: `tests/test_dec6_creator_edit.py` (metadata rules and the confirmed-receipt endpoints: creator who is not an
  admin can GET and PUT, another member gets 403, an admin who is not the creator can, delete stays admin-only).
  `tests/test_it8_receipt_linkage.py` had one assertion that encoded the old admin-only rule; it now expects Bob (who
  made the scanned expense) to be able to edit it and nobody but admins to delete.
- No migration. The requirements document still says only group admins may edit; the scrum master needs to update it.

## 1b. Receipt typed by hand: POST /receipts/manual (not used by the screen at the moment; kept for a typed-receipt flow later)

- File: `backend/app/api/routes/receipts.py`
- What: new `POST /receipts/manual` `{group_id, store?, store_location?, receipt_date?}` makes a receipt that is already
  `read`, with no picture (`file_path` null, `file_type` 'img', `size` 0). The person then adds items with
  `PUT /receipts/{id}/items` and saves with `POST /receipts/{id}/confirm`, exactly like a scanned receipt, so the expense
  gets items, tax, tip and a mini receipt. `GET /receipts/{id}` now also returns `file_type` ('img' = typed by hand).
- Why: the Add expense page needs a way to make a receipt without a photo. No schema change ('img' was already an allowed
  `file_type`). The 7-day picture clean-up ignores these (it only looks at receipts that have a file).
- Tests: `tests/test_dec6_manual_receipt.py`; `tests/test_receipts.py` expected body now includes `file_type`.

## 1c. Profile photo: POST, GET, DELETE /profile/photo

- File: `backend/app/api/routes/profile.py`
- What: the profile had `photo_url` but no way to upload a picture. `POST /profile/photo` (multipart `file`, JPEG, PNG or
  WebP, up to 2 MB) checks it with Pillow, crops it to a square, makes it 256 px and saves it again as a JPEG in
  `uploads/profile_photos/{user_id}.jpg` (git-ignored), then sets `photo_url`. `GET /profile/photo` returns your own
  picture (404 when none). `DELETE /profile/photo` removes it. Only the owner can read a photo.
- Tests: `tests/test_dec6_profile_photo.py`.

## 2. Temporary receipt reader (the reader that calls the hosted model API)

- Files: `temporary-reader/reader.py`, `temporary-reader/worker.py`, `temporary-reader/preprocess.py` (new),
  `temporary-reader/requirements.txt`, and the tests in `temporary-reader/tests/`
- What:
  - `to_backend` returns `subtotal, tax, tip, fees, discounts, total` (fees and discounts summed) and `save_result`
    writes them onto the existing `receipts` columns. The prompt says the total is the last figure that already
    includes tax and tip, never a payment line (tendered, cash, change, card charged), and leaves product codes out of
    item names.
  - `preprocess.py` runs before the model sees a photo: it finds the paper, cuts away the table, flattens the tilt and
    levels the text (OpenCV). It works on a copy; the stored picture is not changed; any doubt or error sends the
    original; PDFs are left alone. New requirements: `opencv-python-headless`, `numpy`.
  - The worker no longer stops after three identical errors. It logs a warning and keeps running until the window is
    closed.
- Why: the review screen and mini receipt need the real total, tax and tip, and a cleaner picture helps the reader.
  The columns already exist on the iteration 8 backend branch.
- Test: `temporary-reader\.venv\Scripts\python.exe -m pytest` (40 passed). No schema or migration change.

## 3. Demo data: backend/seed_monthly_report.py (new file)

- What: a seed for the demo that fills the database with seven customers, three groups (Apartment 4B, Lake Weekend,
  The Capstone Family), a few hundred expenses over the last 60 days (all with confirmed receipts), budgets for every
  group and person, part payments, and a site admin. `python seed_monthly_report.py --refresh` empties every table
  (except `alembic_version`) and seeds again, so it runs against the development database only (it refuses other
  database names). Logins are `<name>@example.com` with `<Name>Password123!`; the admin is `admin@example.com` with
  `AdminPassword123!`.
- `backend/seed.py` was not changed (a backend test imports it).

No migrations were added. No existing file other than the ones named above was changed.

## Front end in the same handoff (no backend change)

- Monthly Report page at `/report` (nav "Monthly Report"), uses `GET /groups/{id}/analysis`.
- Add Expense: category, due date, repeats monthly.
- Expense dialog: real mini receipt from `GET /receipts/{id}`, follows `can_edit` and `can_delete`.
- Budgets page at `/budgets`, uses the budget goal endpoints. Group goals can only be set by group admins.
- Notifications bell in the header, uses the `/notifications` endpoints.
- Test: `cd frontend && npm test` (47 files, 686 tests pass) and `npm run build`. Full details: `SPRINT_8_10_FRONTEND_HANDOFF.md`.
