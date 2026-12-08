# Shared Expense Management Tool

"Collaborative finance for people who actually share their lives." That's the pitch. In practice it means you upload a receipt, the app reads it, and it tells you who owes what. No bank connection, no real money moving. Just an honest ledger for people who already trust each other enough to live together or travel together, which is a different kind of trust than "give me your bank password."

**Live app.** [https://shared-expense-management-tool.onrender.com](https://shared-expense-management-tool.onrender.com). The free host sleeps when nobody is using it, so the first open can take about a minute. A JPEG receipt is read by Cole's model on his PC, so that computer has to be on. This host does not have the optional Haiku key, so a PDF, or a JPEG his PC cannot read, is marked failed.

**Stack.** React (Vite) on the frontend, Bootstrap for CSS. FastAPI (Python), served by Uvicorn, on the backend, with SQLAlchemy and Alembic for the database layer. PostgreSQL for the database.

**Team.** Cole owns frontend and the LLM receipt pipeline. Mick owns the database. Lukas owns the backend. Xander owns documentation and testing, which is why this file exists and isn't three sentences long.

---

**Getting it running.** Prerequisites: Docker Desktop, Python 3.12 specifically (not whatever `python` resolves to on your machine, 3.12 is the version the pinned packages install cleanly against), and Node.js 22 or newer.

```bash
git clone [repo-url]
cd [repo-name]
docker compose up -d
```

**No Docker.** `backend/scripts/dev-postgres.sh start` runs Postgres from your home directory instead. It listens on `127.0.0.1:5432` with user `postgres`, password `postgres`, and database `shared_expense_dev`. The files stay in `~/.local/share/lcmx-postgres`. `backend/scripts/dev-postgres.sh stop` shuts it down, and the same `start` command brings it back after a reboot. The first start needs `embedded-postgres` installed in the backend virtualenv (`pip install embedded-postgres`), which copies the server binaries into that home directory.

Backend:

```bash
cd backend
py -3.12 -m venv .venv          # Mac/Linux: python3.12 -m venv .venv
.venv\Scripts\Activate.ps1      # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env          # Mac/Linux: cp .env.example .env
```

Fill in `.env` (two values, see Environment variables below), then:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Check `http://localhost:8000/health`. It should return `{"status":"ok"}`.

Frontend, second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. On Windows, if PowerShell blocks `npm`, use `npm.cmd` instead.

If you can register an account, log in, and land on the home page, you're set up correctly. Registering through the browser creates a real, working account. If any of these steps lied to you, fix the README instead of just quietly working around it in your head. Nobody else gets the benefit of your workaround if it only lives in your head.

Optional sample data, after `alembic upgrade head`, from `backend` with the virtualenv active:

```bash
python seed.py
```

That only runs against an empty `shared_expense_dev` database. It inserts four accounts with real password hashes:

| Email | Password |
|---|---|
| alice@example.com | AlicePassword123! |
| bob@example.com | BobPassword123! |
| carol@example.com | CarolPassword123! |
| dave@example.com | DavePassword123! |

Alice administers Apartment 4B (roommate). Bob and Carol are accepted members. Dave has a pending invitation there and a declined invitation to Lake Weekend (outing, administered by Bob). Lake Weekend also has an event named Lake Cabin for Alice, Bob, and Carol. Run seed once. A second run stops because those emails already exist.

**Environment variables.** Copy `backend/.env.example` to `backend/.env`. The database URL is required. Receipt upload also reads two optional values:

```text
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/shared_expense_dev
SESSION_EXPIRE_HOURS=168
COOKIE_SECURE=false
EMAIL_VERIFICATION_SECRET=<output of: python -c "import secrets; print(secrets.token_hex(32))">
EMAIL_VERIFICATION_EXPIRE_MINUTES=30
RECEIPT_UPLOAD_DIR=backend/uploads/receipts
MAX_RECEIPT_MB=10
```

`.env` is git-ignored. Don't commit a real secret. That's not a suggestion, it's NFR-SEC-06. You can leave `RECEIPT_UPLOAD_DIR` and `MAX_RECEIPT_MB` out of `.env`. The lines above are the defaults. The receipt reader's key does not go in this file. It goes in `receipt-reader/.env`.

**Receipt upload.** A signed-in group member sends a JPEG or PDF to `POST /receipts` with form fields `group_id` and `file`. A good file is stored and the receipt row is created with status `uploaded`. The wrong type, a file over the size limit, and a corrupt or empty file are refused with a cause and a next step. Nothing is saved in those cases.

`RECEIPT_UPLOAD_DIR` is where those files go. If it is unset, the default is `backend/uploads/receipts`. The directory is created so only the server user can open it, and each file is private too. `MAX_RECEIPT_MB` is the size limit in megabytes. It defaults to 10.

**AI.** The upload route still does not call a model. The reader lives in `receipt-reader/`. The backend starts the reader by itself: when `uvicorn app.main:app` starts, it runs `receipt-reader/worker.py` in a background thread (set `RECEIPT_READER_AUTOSTART=0` to turn that off). It polls the database, sends each picture first to Cole's fine-tuned model (llama-server over Tailscale, `VLM_BASE_URL`, default `https://coltonspc.tail13e8fe.ts.net/v1`), falls back to Haiku 5.5 when that is unreachable or gives a bad reply twice, and sets the receipt to `read` or `failed`. The Anthropic key is optional. The live site does not have one. Without it there is no fallback, and a receipt Cole's model cannot read is marked `failed`. A failed read is a different outcome from an upload rejection.

The reader's optional key and its settings live only in `receipt-reader/.env`, which git ignores (`receipt-reader/.env.example` shows the names). Never commit that file. Copy nothing secret into the backend `.env`. See `receipt-reader/README.md` for details. The backend's `requirements.txt` includes the reader's packages, so `pip install -r requirements.txt` covers both.

A note on `db_starter_old/`: that folder is Mick's schema notes and early migration drafts, not the startup path. It uses a different port and password than the Docker database above. Run the app from `backend/` as described, treat `db_starter_old/` as reference, not instructions.

---

**How to actually use the thing**, as it stands today. This is the part a grader or a demo audience sees, so it's worth knowing cold, and worth being honest about what's real versus planned.

**Built and working in the browser (as of Dec 8, 2026, commit `f64e1ee`):** register with an email and a password (eight characters, one capital letter, one symbol, typed twice), log in, change settings, and log out. Home lists your groups and your pending invites from the server. From there you can create a group, invite people, accept or decline an invite, open a group, create an event, and remove a member from Group settings. You can add an expense with an even, custom, or percentage split, edit an expense you created (or any expense as group admin), delete an expense (group admin), see balances, and record a settlement (Pay or Mark received). You can upload a JPEG or PDF receipt. The backend starts the reader on its own. A JPEG that Cole's model reads moves on to check and assign items, then save them as an expense. You can delete the receipt picture and keep the items. You can set monthly budget goals (group goals need a group admin), read the Monthly Report for a month or a date range, mark a bill as repeating monthly, see Activity, and read notifications in the bell. A new notice also pops up while you are signed in. Site staff log in at `/admin/login` and see counts only. Any unknown URL redirects to /login, and the signed-in pages do the same when there is no valid session.

**Built and working in the API:** everything above, plus granting and revoking site admins (`/admin/users`). Groups and events come from the server, so a cleared browser still shows them after you log in. The full list is at `/api/docs` and in the user guide.

**Not built, on purpose or not yet:** password reset, account deletion, comments and reactions, and spending advice. Receipts are read by Cole's fine-tuned Qwen model on Cole's PC (over Tailscale), with Haiku as the fallback; the reader runs in a background thread that the backend starts. The 7-day picture cleanup and the recurring-bill job are scripts you run by hand (`python -m scripts.cleanup_receipt_pictures`, `python -m scripts.process_recurring_expenses`).

---

**Groups and events, in the browser.** Both servers from the setup above have to be running. Open `http://localhost:5173`, register or log in, and use two accounts if you want to see an invite answered by someone else. A second browser profile, or a private window, keeps the second login.

1. Home shows a greeting, **Your groups**, and **Pending invites**. Accept or Decline updates the lists on that page without a refresh.
2. **Groups** (`/groups`) shows the groups from the server and a Create group button.
3. Create group (`/groups/new`): enter a name, pick `roommate`, `partner`, `family`, or `outing`, and invite people by email. Cancel saves nothing. Success opens the group page. You are the accepted administrator.
4. An invite to an email with no account is reported as registration required, and no membership is created. An email that already belongs to the group is refused.
5. The invited person logs in, sees the invite on Home, and accepts or declines it. Only they can answer, and only while it is pending. An accepted group shows up under Your groups on that device.
6. The group page (`/groups/:groupId`) shows the name, type, and accepted members, plus New event and Group settings.
7. New event (`/groups/:groupId/events/new`): enter a name, then choose All members or pick people. Create event stays off until at least one member is selected. An empty member list is rejected. The new event is listed on the group page from the server.
8. Group settings (`/groups/:groupId/settings`): accepted members are Admin or Member, and pending invites are listed too. Add a member by email. Remove is for administrators. A member whose balance is zero is removed immediately. The group's only administrator cannot be removed. A nonzero balance warns and waits for confirmation. `get_member_balance()` sums that member's rows in `balances` for the group. Handing the admin role to someone else is not available yet.

**The same flow over the API.** The server is `http://localhost:8000`. The same endpoints are listed at `http://localhost:8000/docs`. These steps use `curl` because two people need two session cookies, and one browser tab only keeps one.

Login stores an `access_token` cookie. Register does not log you in. Passwords need eight characters, one capital letter, and one symbol. Group type is one of `roommate`, `partner`, `family`, or `outing`.

From `backend`, create three accounts and save each login cookie. Delete the `.cookies` files when you are done. They are session tokens.

```bash
curl -s -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","password":"AdaPassword123!"}'

curl -s -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"bailey@example.com","password":"BaileyPassword123!"}'

curl -s -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"casey@example.com","password":"CaseyPassword123!"}'

curl -s -c ada.cookies -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"ada@example.com","password":"AdaPassword123!"}'

curl -s -c bailey.cookies -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"bailey@example.com","password":"BaileyPassword123!"}'

curl -s -c casey.cookies -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"casey@example.com","password":"CaseyPassword123!"}'
```

Each login response includes that user's `id`. Write those three numbers down. The later commands use `ADA_ID`, `BAILEY_ID`, and `GROUP_ID` as stand-ins. Replace those words with the numbers from the responses before you run them.

Ada creates the group. She becomes its accepted administrator. The response `id` is `GROUP_ID`.

```bash
curl -s -b ada.cookies -X POST http://localhost:8000/groups \
  -H "Content-Type: application/json" \
  -d '{"name":"Saturday Market","group_type":"outing"}'
```

Ada invites Bailey, then Casey. An invite to an email with no account returns `registration_required` and does not create a membership.

```bash
curl -s -b ada.cookies -X POST http://localhost:8000/groups/GROUP_ID/invitations \
  -H "Content-Type: application/json" \
  -d '{"email":"bailey@example.com"}'

curl -s -b ada.cookies -X POST http://localhost:8000/groups/GROUP_ID/invitations \
  -H "Content-Type: application/json" \
  -d '{"email":"casey@example.com"}'
```

Bailey accepts. Casey declines. Only the invited person can answer, and only while the invitation is pending.

```bash
curl -s -b bailey.cookies http://localhost:8000/groups/invitations/pending

curl -s -b bailey.cookies -X POST http://localhost:8000/groups/GROUP_ID/invitations/accept

curl -s -b casey.cookies -X POST http://localhost:8000/groups/GROUP_ID/invitations/decline
```

Ada lists accepted members. Bailey is there. Casey is not.

```bash
curl -s -b ada.cookies http://localhost:8000/groups/GROUP_ID/members
```

Ada creates an event for herself and Bailey. An empty `member_ids` list is rejected with 422. Every id in the list has to be an accepted member of that group.

```bash
curl -s -b ada.cookies -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{"name":"Flower stall","group_id":GROUP_ID,"member_ids":[ADA_ID,BAILEY_ID]}'

curl -s -b ada.cookies -X POST http://localhost:8000/events \
  -H "Content-Type: application/json" \
  -d '{"name":"Nobody","group_id":GROUP_ID,"member_ids":[]}'
```

Removal has three cases. Only an administrator can remove someone, and removal deletes the membership, not the account.

1. A member whose balance is zero is removed immediately.

```bash
curl -s -b ada.cookies -X DELETE http://localhost:8000/groups/GROUP_ID/members/BAILEY_ID
```

2. A member with a nonzero balance is refused with 409 until the caller sends `?confirm=true`. `get_member_balance()` sums that member's `balances` rows for the group. The tests `test_balance_requires_confirmation` and `test_balance_removal_with_confirmation` cover the warning.

3. The group's only administrator cannot be removed. This returns 409, and Ada is still a member.

```bash
curl -s -b ada.cookies -X DELETE http://localhost:8000/groups/GROUP_ID/members/ADA_ID
```

---
**Project structure.**

```
.
├── backend/
│   ├── app/
│   │   ├── api/            # auth, profile, groups, invitations, memberships, events, expenses, receipts, settlements
│   │   ├── core/           # security.py
│   │   ├── db/             # session.py
│   │   ├── schemas/        # request/response schemas
│   │   └── main.py
│   ├── alembic/
│   │   └── versions/       # through the Iteration 7 receipt and settlement migrations
│   ├── tests/
│   ├── models.py
│   ├── requirements.txt
│   ├── seed.py
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── lib/
│   │   └── pages/
│   └── tests/
├── receipt-reader/       # receipt reader, started by the backend; its .env is git-ignored
├── db_starter_old/         # schema notes, not the startup path
├── docker-compose.yml
├── projectcharter.md
├── projectrequirements.md
├── planningdoc.md
├── systemarchitecture.md
├── testplan.md
├── testspec.md
├── testreports.md
├── teameffortestimation.md
└── userguide.md
```


**Tests.** From `backend`, with the virtualenv active and Postgres migrated: `pytest`. That suite includes creating a group, inviting then accepting or declining, the three removal cases (zero balance, outstanding balance, sole administrator), expenses, receipts, and settlements. From `frontend`: `npm test` (587 tests on Nov 24, 2026). The frontend tests do not need the database. The backend tests do. From `receipt-reader`, after its own virtualenv is installed: `pytest` (54 tests, no network).

The Charter and NFR-QUA-01 name unittest (PyUnit). This repo uses pytest for the backend and Vitest for the frontend. That is the recorded exception for OI-26. pytest can still run unittest-style tests, so a test written for PyUnit is not lost.

**Workflow.** Backlog lives in JIRA, seeded from the Requirements Spec, every story tagged with a requirement ID, an owner, and an hour estimate. Sprints run Monday to Friday, one week each. Done means merged, tested, reviewed by someone who isn't you, and runnable from this README with no secret manual steps you forgot to write down. Full regression suite runs at every sprint close, not just at the end of the semester when it's too late to fix anything.

**Scope, the boundaries that don't move.** No real bank access. No real money moving, "settle up" just marks a debt as handled outside the app. No enforcement of budget rules, the app reports, you decide. No admin access to any individual user's data, full stop. Full detail's in the Charter, Section 4.2.

**Other project docs.** `projectcharter.md` and `projectrequirements.md` at the repo root. [Iteration Plan location TBD, see questions below.]

---

CS451R, Professor Jawad, Fall 2026 capstone.

