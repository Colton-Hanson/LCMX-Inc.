# Sprint 8 and 10 Frontend Handoff

Everything the frontend gained on top of Sprint 7, what it needs from the backend, what was changed on the backend to make it work, what is tested, and what is still open. Written Dec 6, 2026 (branch `frontend-sprint8-10`, built on the iteration 8 backend branch).

Older notes: `SPRINT7_FRONTEND_HANDOFF.md` (Sprint 7 and how to run), `BACKEND_NOTES.md` (ideas for the backend), `CHANGES_DEC6.md` (every backend edit made this weekend), `README.md` (page and file reference).

---

## 1. Tickets

| Ticket | What | Where |
|---|---|---|
| SCRUM-149 | Add expense: category, due date, "repeats monthly" | `AddExpensePage.jsx` |
| SCRUM-150 | Budgets (personal and group goals) | `BudgetsPage.jsx`, `lib/budgetRows.js`, `api/budgets.js` |
| SCRUM-151 | Monthly Report (the mockup's Analysis page) | `ReportPage.jsx`, `report.css`, `lib/report*.js`, `components/report/` |
| SCRUM-152 | Notifications bell with unread badge | `NotificationsBell.jsx`, `api/notifications.js` |
| SCRUM-158 | Keyboard, screen reader and axe pass, UI polish | everywhere, see section 9 |

Not ours: the Activity page (another team member's ticket). It was left as it was.

---

## 2. How to run it

You need Node.js 22 or newer and the backend running (see the main README).

```
cd frontend
npm install
npm run dev        # http://localhost:5173
npm test           # from a C:\ path (upper-case drive letter), see section 11
npm run build
```

Seed data (backend side): from `backend\` with the venv active, `python seed_monthly_report.py --refresh` wipes the dev database and seeds it again. Logins are `<name>@example.com` with password `<Name>Password123!` for alice, bob, carol, dave, john, lisa and emma.

The temporary receipt reader is separate: double-click `temporary-reader\Start_Receipt_Reader.bat` after the database and backend are up (its README has the details).

---

## 3. Navigation

Home, Groups, Balances, Budgets, Monthly Report, Activity (Activity last, as the mockup has it). Then Add Expense, the bell and the profile picture, always together at the right edge.

On a phone (under 576 px) the bar is one row: the pie mark in a soft teal box is Home, then GRP, BAL, BGT, RPT, ACT. Every link has no `aria-label`; its accessible name is the visible short label plus a visually hidden full name ("GRP Groups"), so voice control can say what it sees. Home shows only the pie, and its hidden name is "Home".

Routes added or changed: `/report`, `/budgets`, `/receipts/:id/edit`. Existing: `/home`, `/groups`, `/groups/:id`, `/balances`, `/activity`, `/settings`, `/receipts/new`, `/receipts/:id`, `/receipts/:id/review`, `/expenses/new`, `/groups/:id/expenses/new`.

---

## 4. Pages

### Monthly Report (`/report`, page title "Monthly Expense Report")
A port of the mockup's Analysis page: a left column of numbers and a right column with the expense list.
- Left: group and month pickers, Total expenses, Your portion, You still owe, the percent you paid and the biggest expense, **Views** (Expenses, Who owes what still, By category, Paid vs your split, Biggest expenses, Receipts, Trends by week), Budget check and Suggestions. Each Views option is a shaded box with a teal mark down its right edge.
- Right: search, filter chips (All, Has receipt, You paid, Over $100), Daily totals switch, sort, a colour bar of who paid, and the expense table. Every row has a grey line. A row opens to a **split wheel** (one slice per person, percent inside) with who paid, who owes the payer, and each person's amount.
- The one deliberate difference from the mockup: the wheel has **no leader lines**. Each slice shows a tip (name, amount, percent, what they owe) on mouse hover, keyboard focus, or a finger touching or sliding over it (the tip sits above the fingertip). The same numbers are in a plain list for screen readers.
- Month list: only months that have expenses in the group; quick ranges (Last 3, 6, 12 months) only when there is more than one month; "All time" last (at most 12 months, the server's limit).
- **You still owe** is the exact net for the months shown (from `GET /balances` per pair, with the settled amounts), with a caption "Running balance, all months: $X". Per-month nets are exact but do not add up to the running balance because of offsets and settlements. Your share is red when you owe the payer, green otherwise, and grey $0.00 if you are not in the expense.
- Desktop: the list box is only as tall as its rows and never taller than the left column (down to the bottom of Suggestions); it scrolls inside after that.
- Phone order: title, pickers, the three totals, the search box and list, then the small metrics, Views, Budget check, Suggestions. The title is one line, centered. Names under "Owe X on this expense" sit in a grid (2 across for 3 or 4 names, 3 across for 5 to 9, 4 across after).
- Suggestions: the expense name and the category word are teal.
- Animations are the mockup's (row 0.4 s, arrow 0.35 s, drawer 0.4 s, pop-in, 1.6 s flash, 0.15 s switch) and stop under `prefers-reduced-motion`.
- Data: `GET /groups/{id}/analysis`, `GET /groups/{id}/expenses`, `GET /balances`, the budget routes. Suggestions and Trends by week are worked out in the browser from the expense list.

### Add expense (Enter by hand)
One expense: title, total, paid by, category (four suggestions or your own), due date, "Repeats monthly" (needs a due date), "Create a receipt", who is in, how to split (Even, Custom, Percentage), Save expense and Cancel. "Create a receipt" starts ticked and only shows or hides the **mini receipt** in the empty space beside the split; saving always saves one expense. Fields are centered; Paid by is narrower; the due date box is only as wide as a date. "Repeats monthly" and "Create a receipt" sit on one line.

### Receipts (scan, review, edit)
- Status card, review screen and mini receipt show Items subtotal, Tax, tip & fees, Discount and the Receipt total. When the server has cleared the total (it does after an item edit) it is built from the parts.
- The review screen copies the server's rounding (`lib/receiptAllocation.js`, whole cents, BigInt) so the cents shown are the cents saved; a leftover cent is marked "+1¢" and explained. Even, Custom and Percentage choose how the receipt is shared. Category is sent on confirm.
- Product codes of five digits or more are removed from item names. "Left out" shows only when something is left out. The false "items don't add up to the total" warning is gone (tax is counted).
- The picture is deleted by the server when the expense is saved, so the delete-picture button was removed and the screen says so. A picture already gone shows "Picture removed". The picture opens larger with zoom (`PictureViewer.jsx`).
- A saved scanned expense is edited at `/receipts/:id/edit` (`GET` and `PUT /receipts/{id}/confirmed`). Cancel or Save returns to where the edit started (Balances or the group page).

### Balances
Opens on the current month when it has expenses (else all months). Rows have three short lines under the name (group, then the one expense or "N expenses" with the caret beside it); the amount, its day and Mark received or Pay sit in a right column at every width. The name is teal, "owes you" and "You owe" are white. Opening a row keeps the group name and spans the expense list to the right edge, dollars at the edge, Edit under each amount. Settlement history shows the other person's name in teal and "(manual)" in the same yellow as the Received (manual) pill. Four short notes under the list (the app does not move money; Pay records a payment made outside the app; Received (manual) is payment unconfirmed; a recorded payment can't be undone). Editing an expense from here and cancelling comes back here.

### Home
Add an expense first on a phone, then the three balance cards (Owed to you, You owe, this month; the first two open Balances, the third opens the Monthly Report) and Recent activity (10 newest, no scrolling, "See all" at the top and "+N more entries" at the bottom, both to Activity). Group names are teal with the pie mark after the name.

### Groups and a group
Group cards have a teal outline and fill teal while pressed; the pie mark follows the name. On a group page, Recent expenses and Events each have Expand all / Collapse all. An expense made with "Repeats monthly" shows "Repeats monthly · next due <date>" and a copy made by the backend shows "Monthly copy". **Events:** each event is its own section with one caret: closed it says who paid and how many split it; open it lists each payer in name order with their expenses (one tight line each) and "Owed to <payer>: <names and amounts>". On a phone an expense row has the title on its own line with the amount and the edit and trash icons under it.

### Budgets (`/budgets`)
Personal and group goals by category and an overall goal, with progress bars, "left" amounts and the note that goals never block a purchase. Per-person goals for a group (`per_person`) show each member's progress. Buttons are trimmed with a divider.

### Notifications bell
Unread badge from `GET /notifications/unread-count`, a list from `GET /notifications`, mark one read, mark all read. Opens as a menu (pinned to the screen edges on a phone).

### Settings
Profile photo upload and remove (`POST`, `GET`, `DELETE /profile/photo`), shown in Settings and the top bar. Back arrow to Home.

---

## 5. Backend routes the frontend uses (new in 8 and 10)

| Call | Route |
|---|---|
| `getAnalysis` | `GET /groups/{id}/analysis?start_month&end_month` |
| budgets | `GET /groups/{id}/budgets/{YYYY-MM}`, `GET /budgets/me/{YYYY-MM}`, `PUT .../goals/{category}` (body `limit_amount`, `effective_on`, `per_person`) |
| notifications | `GET /notifications`, `GET /notifications/unread-count`, `PUT /notifications/{id}/read`, `PUT /notifications/read-all` |
| activity | `GET /activity` |
| confirmed receipt | `GET` and `PUT /receipts/{id}/confirmed` |
| create expense | `POST /expenses` with `category`, `due_date`, `repeats_monthly` |
| profile photo | `POST`, `GET`, `DELETE /profile/photo` |

Used from before: groups, members, events, balances, settlements, receipts upload, read, items, confirm and picture, expenses list, edit and delete.

---

## 6. Backend changes made this weekend

All are small and documented with files, reasons and how to test in `CHANGES_DEC6.md`.
1. **Edit rule:** the person who made an expense or a group admin can edit any expense, scanned ones included (`can_edit` in `expenses.py`, `expense_mutations.py`, `receipt_confirmation.py`). Delete stays group-admin only. `projectrequirements.md` still says admin only.
2. **`POST /receipts/manual`** (a receipt typed by hand): exists and is tested, but the screen does not use it now.
3. **`file_type`** added to `GET /receipts/{id}`.
4. **Profile photo** routes (Pillow, 256 px JPEG).
No migration. Tests: `tests/test_dec6_creator_edit.py`, `test_dec6_manual_receipt.py`, `test_dec6_profile_photo.py`, and two updated assertions in `test_it8_receipt_linkage.py` and `test_receipts.py`.

---

## 7. The receipt reader (`temporary-reader/`)

- The reader now sends subtotal, tax, tip, fees, discounts and total, and its prompt says the total is the last figure that already includes tax and any tip, never a payment line. It leaves product codes out of item names.
- `preprocess.py` runs before the model: it finds the paper, cuts away the table, flattens the tilt and levels the text (OpenCV). It works on a copy; the stored picture is not changed; any doubt sends the original; PDFs are left alone. Adds `opencv-python-headless` and `numpy` to `requirements.txt`. On a busy photo (a hand, food around the receipt) it finds no paper and sends the original.
- The worker no longer stops after three identical errors: it logs a warning and keeps running until the window is closed.
- Swapping to the local model is a later step Cole is porting: Qwen3.5-2B Q4_K_M (4-bit, LoRA, GPU) with RapidOCR on the CPU. It needs an adapter with the same output (`check_reply` and its arithmetic check stay). He reported about 47% untuned and 95.7% on the last tuned run. Those figures are his, and the Haiku accuracy numbers do not carry over.

---

## 8. Design rules followed

One red (#ff6b6b) for every amount owed and every error. Teal for names and links. Yellow (`--manual`) for anything recorded by hand. Phone sizes were checked at 375 px (iPhone SE) and 320 px. Main buttons and links are at least 44 px; a few small controls (the filter chips, Expand all and Show both) are smaller by design and axe does not flag them. Money is whole cents everywhere in code, never floats. Comments say why, in plain words.

---

## 9. Accessibility (SCRUM-158)

- Every control has a visible label or an accessible name; icons are hidden from screen readers; headings do not skip; one `main` per page; focus outlines are visible.
- axe (WCAG 2 A and AA, 2.1 AA, 2.2 AA and best practice) was run in a real browser at 1280 and 375 px on Home, Groups, a group, Balances (closed and expanded), Budgets, Monthly Report (rows and popups open), Activity, Settings, Add expense, the receipt pages, the bell and the expense dialog: **0 violations**, and no sideways scrolling. A separate script checks names, alt text, headings, landmarks, language and duplicate ids: nothing found.
- Reduced motion is respected. The split wheel works with the keyboard (Tab to a slice).

---

## 10. What is not done

- **Recurring copies:** the daily script `python -m scripts.process_recurring_expenses` makes the monthly copies and has to be run by a scheduler on the host. Nothing schedules it (run it by hand for a demo).
- `POST /receipts/{id}/attach` is unused (the design deletes pictures after saving).
- No crop dialog for the user: an automatic crop in the reader replaced it.

---

## 11. Tests and checks

- **Frontend:** `npm test` from a `C:\` path (an upper-case drive letter; a lower-case one makes hundreds of tests fail with "Invalid Chai property"). If the PC is busy use `npx vitest run --maxWorkers=2 --testTimeout=60000`; under heavy load a few tests time out and pass when re-run. Last full run: 47 files, 686 tests passed; `npm run build` passed.
- **Backend:** `pytest` 375 passed (with the Dec 6 tests). **Reader:** 40 passed.
- **Browser (Brave, real seeded data):** the accessibility run above; an end-to-end scan (upload a photo, the reader reads it, review, save) passed twice and the saved expense appears with its receipt linked; editing a scanned expense from Balances and cancelling returns to Balances.
- `tests/` also has a test file per feature added here: `report`, `receiptAllocation`, `receiptPort`, `homeSummary`, `balancesMonth`, `activity`, `navLabels`, `budgets`, `notificationsBell`, `receiptSlip`, and updates to the Sprint 7 files.

---

## 12. Extra important notes

**Run the receipt reader (with the automatic crop and straighten).** The reader crops the picture to the paper and straightens it by itself before the model reads it (`temporary-reader/preprocess.py`), so there is no flag or setting to turn on. Start the database and the backend first, then from the repo folder:

```
cd temporary-reader
.\Start_Receipt_Reader.bat
```

or, without the script:

```
cd temporary-reader
.venv\Scripts\python.exe worker.py
```

If the reader was set up before the crop step was added, install its two new packages (OpenCV and numpy) once from the same folder:

```
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

The reader needs its own `temporary-reader\.env` with the API key (the `.bat` asks for it the first time and keeps it out of git). It runs until the window is closed; it keeps going after a failed receipt.

**Reseed the dev database.** This empties every table in the development database and fills it again with the demo data (seven customers, three groups, about 60 days of expenses, budgets, and part payments). From the repo folder, with the database and `backend\.env` in place:

```
cd backend
.venv\Scripts\activate
python seed_monthly_report.py --refresh
```

It only runs against the development database name and refuses any other. The full description and numbers are in section 13. Log in afterwards as `alice@example.com` with `AlicePassword123!` (the same pattern for bob, carol, dave, john, lisa and emma). After a reseed everyone has to log in again.

**Backend edits.** The backend changes made for this sprint are all listed in `CHANGES_DEC6.md`, with the file, the reason and how to test each one.

---

## 13. The demo data (`backend/seed_monthly_report.py`)

**How it works.** It fills an empty, migrated development database with realistic data so every screen has something to show. The data is the same every run (fixed seed 2026; `SEED=n` gives a different but repeatable set). Dates are counted back from the day it runs: the oldest expense is about 60 days old and the newest is today. `SCALE` (default 6) makes more or fewer expenses. Run plainly, it does nothing if the sample accounts already exist; `--refresh` empties every app table (not `alembic_version`) and seeds again with fresh dates. It refuses to run on any database other than the development one. Every expense is built the way the real receipt confirmation builds one: it has a confirmed receipt with items, tax and tip, the amounts go through the same cent-exact allocation as the server, and the split is even, percentage or custom. Payers take turns, so everyone pays for some things. After the expenses it records part payments between people so Balances and the settlement history have content.

**What it creates (numbers from one run on Dec 6, 2026):**

| What | How many |
|---|---|
| Customer accounts | 7: alice, bob, carol, dave, john, lisa, emma (`<name>@example.com`, password `<Name>Password123!`) |
| Groups | 3: Apartment 4B (alice is the admin), Lake Weekend (bob), The Capstone Family (dave) |
| Events | 2 |
| Expenses | 262, every one with a confirmed receipt (31 different stores), total $16,101.71 |
| How far back | Oct 7 to Dec 6 (60 days): 115 in October, 124 in November, 23 in December |
| By group | Apartment 4B 136 ($10,771.48), Lake Weekend 60 ($3,030.92), The Capstone Family 66 ($2,299.31) |
| Categories | food 69, household 47, groceries 38, entertainment 33, other 32, transport 29, utilities 12, rent 2 |
| Monthly bills | 2 (rent and internet, marked "repeats monthly") |
| Budgets | 20 (a goal set for every group and every person, this month and last), 76 category goals |
| Part payments | 79 between people, $2,550.44 in total, Nov 11 to Dec 6 (they show in Settlement history) |
| Notifications and activity | 1,199 activity rows, so the bell has unread items |
| Pending invite | dave is pending in Apartment 4B and accepted in the other two groups |

**Who paid for the most things:** alice 50 expenses ($5,960.25), emma 49, bob 48, carol 43, john 38, lisa 20, dave 14 (the last two are each in only two groups).

**Who owes what after the part payments** (what each account still owes other people, and what other people owe it; "rows" counts a person in a group, so the same person in two groups counts twice):

| Account | Still owes | Owed by others |
|---|---|---|
| emma | **$0.00, nothing due (the only fully paid-up account)** | $37.16 from 5 rows |
| alice | $33.79 to 3 rows | **$953.55 from 9 rows (is owed the most)** |
| dave | $49.03 to 5 rows | $78.28 from 5 rows |
| lisa | $92.91 to 6 rows | $19.49 from 4 rows |
| john | $278.37 to 3 rows | $85.26 from 6 rows |
| bob | $443.39 to 10 rows | $74.27 from 3 rows |
| carol | **$447.03 to 9 rows (owes the most)** | $96.51 from 4 rows |

So for a demo: log in as **emma** to show an account with no payments due, as **carol** or **bob** to show the most payments due, and as **alice** to show the account everyone owes. In total 36 balance rows are still open, worth $1,344.52.
