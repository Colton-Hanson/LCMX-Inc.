# User Guide: Shared Expense Management Tool

*CS451R Agile Software Engineering Capstone, Fall 2026 · Required document 7*

| Field | Entry |
|---|---|
| Product | Shared Expense Management Tool |
| Team | LCMX Inc.: Colton "Cole" Hanson, Mick Leinbach, Lukas Viskovic, Xander McKie |
| Document owner | Xander McKie |
| Instructor | Shah, Syed Jawad Hussain |
| Sponsor | Commerce Bank mentors |
| Version and date | 2.3, December 8, 2026 |
| Status | Final for delivery. Live app: https://shared-expense-management-tool.onrender.com. Section 2 is how to run it on your own computer. |

## Contents

1. [What the app does](#1-what-the-app-does)
2. [Installation](#2-installation)
3. [Using the app](#3-using-the-app)
4. [What is not built](#4-what-is-not-built)
5. [API](#5-api)
6. [Troubleshooting](#6-troubleshooting)

---

# 1 What the app does

The Shared Expense Management Tool keeps a shared ledger for people who split costs: roommates, partners, families, and friends on a trip. You put people in a **group**, add what someone paid as an **expense**, choose how to **split** it, and the app keeps a running **balance** of who owes whom.

It never connects to a bank and never moves money. When someone pays you back outside the app, you record it, and the balance changes.

| Available now (Dec 8) | Not built |
|---|---|
| Create an account, log in, log out, including at the live address above | Password reset, deleting an account, comments, reactions, and spending advice |
| Profile, photo, email and password changes | Granting or revoking other site admins from the dashboard (the API can do it, section 5) |
| Groups, invitations, members | Making another member a group admin (the **Make admin** button is disabled) |
| Events for part of a group | |
| Add an expense with an even, custom or percentage split | |
| A monthly bill that repeats, added once per due month | |
| Edit an expense you added, or any expense as a group admin; delete an expense (group admin) | |
| Balances, and settle up (Pay or Mark received) | |
| Budgets that warn when you pass a goal and never block the expense | |
| Monthly report, including an empty state when the range has no expenses | |
| Activity for expenses and payments you are part of | |
| A notifications bell for changes that involve you | |
| Upload a receipt, review it, and delete its picture | |
| Site admin login, counts dashboard, and access denied | |
| Works on a phone and a computer | |

---

# 2 Installation

Open the live app at https://shared-expense-management-tool.onrender.com. The free host sleeps when nobody is using it, so the first open can take about a minute. The rest of this section is how to run the same app on your own computer.

## 2.1 What you need

| Software | Version | Why |
|---|---|---|
| Docker Desktop | Current | Runs the PostgreSQL database |
| Python | 3.12 | Runs the backend; the pinned packages install cleanly on 3.12 |
| Node.js | 22 or newer | Runs the frontend |
| Git | Any | Gets the code |

No Docker? `backend/scripts/dev-postgres.sh start` runs PostgreSQL from your home folder instead (see the README).

## 2.2 Get the code and start the database

```bash
git clone https://github.com/Colton-Hanson/LCMX-Inc..git
cd LCMX-Inc.
docker compose up -d
```

This starts PostgreSQL 16 on port 5432 with the database `shared_expense_dev` (user `postgres`, password `postgres`).

## 2.3 Start the backend

Windows (PowerShell):

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Mac or Linux:

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Open `backend/.env` and set these values:

| Setting | Example | Meaning |
|---|---|---|
| `DATABASE_URL` | `postgresql+psycopg://postgres:postgres@localhost:5432/shared_expense_dev` | Where the database is |
| `EMAIL_VERIFICATION_SECRET` | Any long random string, for example the output of `python -c "import secrets; print(secrets.token_hex(32))"` | Signs email-change codes |
| `SESSION_EXPIRE_HOURS` | `168` | How long you stay logged in (168 hours is 7 days) |
| `COOKIE_SECURE` | `false` on your computer over plain HTTP; `true` whenever the app is served over HTTPS, as on the demo laptop | Whether the login cookie is sent only over HTTPS |
| `EMAIL_VERIFICATION_EXPIRE_MINUTES` | `30` | How long an email-change code works |

Never commit `.env`; it is ignored by git on purpose.

Create the tables and start the server:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

Open `http://localhost:8000/health`. It should show `{"status":"ok"}`.

## 2.4 Start the frontend

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. On Windows, if PowerShell blocks `npm`, type `npm.cmd` instead.

You are set up correctly if you can create an account, log in and reach the Home page.

## 2.4.1 Receipt reader

Nothing extra to start. When the backend starts, it runs the reader in `receipt-reader/` in the background. A JPEG goes to Cole's fine-tuned model on his PC. If that computer is off or cannot be reached, the receipt is marked failed unless `receipt-reader/.env` has the optional Haiku key. A PDF needs that key. Git ignores `.env`. Never commit it.

On the live site the same reader starts with the server. Cole's PC has to be on for a JPEG to be read. The live site does not have the Haiku key.

## 2.5 Optional: sample data

Both scripts need the backend virtual environment and the development database `shared_expense_dev`.

The small sample runs once, on an empty database:

```bash
python seed.py
```

It creates four accounts, two groups (Apartment 4B and Lake Weekend), one event and nine expenses.

| Email | Password |
|---|---|
| alice@example.com | AlicePassword123! |
| bob@example.com | BobPassword123! |
| carol@example.com | CarolPassword123! |
| dave@example.com | DavePassword123! |

The demo snapshot fills the whole app: seven people, three groups, expenses with receipts, budgets, part payments, and notices. Use this before a demo video so the balances are already there.

```bash
python seed_monthly_report.py --refresh
```

`--refresh` empties the development tables and fills them again. It refuses any other database. Without `--refresh`, the script does nothing if the sample accounts already exist. The default amount of expenses is the snapshot below. Section 13 of `frontend/SPRINT_8_10_FRONTEND_HANDOFF.md` has the full counts.

| Email | Password | In the default snapshot |
|---|---|---|
| alice@example.com | AlicePassword123! | Owed the most ($953.55) |
| bob@example.com | BobPassword123! | Between the two |
| carol@example.com | CarolPassword123! | Owes the most ($447.03) |
| dave@example.com | DavePassword123! | Between the two |
| john@example.com | JohnPassword123! | Between the two |
| lisa@example.com | LisaPassword123! | Between the two |
| emma@example.com | EmmaPassword123! | Owes nothing. She is paid up. |

The paid-up account is Emma. A chat note called her Ellie. The script uses `emma`. Those dollar amounts are the Dec 6 default seed. A different `SEED` value changes them.

---

# 3 Using the app

The screenshots below are from a Selenium walkthrough of the running app on Nov 24, 2026. Each step is marked pass, fail, or not run in the [browser checklist](userguide-images/checklist.md). The bar across the top of every page has **Home**, **Groups**, **Balances**, an **Add expense** button and your account menu.

## 3.1 Create an account and log in

![Log in page](userguide-images/01-login.png)

1. Choose **Create an account**.
2. Enter your email and a password, then type the password again. A password needs at least 8 characters, one capital letter and one symbol. The page shows each rule you have not met yet.
3. After you register, the app logs you in and opens Home.

Next time, enter your email and password on **Log in**. You stay logged in for 7 days unless you log out. If you type the wrong email or password, the message does not say which one was wrong; that is on purpose.

## 3.2 Home

![Home page](userguide-images/02-home.png)

Home greets you and lists **Your groups**. Invitations waiting for you appear below it. **See all** opens the Groups page.

## 3.3 Create a group and invite people

![Create group page](userguide-images/03-create-group.png)

1. Choose **Groups**, then **Create group**.
2. Enter a **Group name**.
3. Pick a **Group type**: Roommate, Partner, Group outing or Family.
4. Type a person's email under **Invite members by email** and choose **Add**. Repeat for each person. The × removes someone from the list.
5. Choose **Create group**. **Cancel** saves nothing.

You become the group's admin. Invited people show as pending until they accept. An invite only reaches people who already have an account.

## 3.4 Answer an invitation

![An invitation on Home](userguide-images/04-home-invite.png)

When someone invites you, the invitation appears on your Home page. Choose **Accept** to join, or **Decline**. Accepting adds the group to Your groups straight away.

## 3.5 The group page

![Group page](userguide-images/08-group-page.png)

Open a group from Home or Groups. The group page shows:

- **Recent expenses:** the 5 newest, each with who paid, the date, the total and your share. Open **Split between N people** to see everyone's share.
- **Events:** smaller circles inside the group.
- **Members:** everyone in the group and who the admin is.
- Buttons for **Add expense**, **New event** and **Group settings**.

## 3.6 Create an event

![Create event page](userguide-images/06-create-event.png)

An event is for costs only some members share, like one dinner during a trip.

1. On the group page, choose **New event**.
2. Enter an **Event name**.
3. Choose **All members**, or **Pick members** and select people. You need at least one person.
4. Choose **Create event**.

## 3.7 Add an expense and choose a split

![Add expense page](userguide-images/07-add-expense.png)

1. Choose **Add expense** on the group page or in the top bar.
2. Check the **Group**, then enter a **Title** (up to 100 characters) and the **Total ($)** in dollars and cents.
3. Pick who it was **Paid by**.
4. Under **Who is in this expense?**, select the people sharing it. Everyone in the group starts selected.
5. Under **How to split it**, choose:
    - **Even:** everyone pays the same. If the total does not divide exactly, one person gets the leftover cent, and the page says who (`+1¢`).
    - **Custom:** type each person's amount. The amounts must add up to the total.
    - **Percentage:** type each person's percentage. The percentages must add up to 100.
6. Check each person's share in the preview, then choose **Save expense**.

Your share and the balances update as soon as it saves.

## 3.8 See your balances

![Balances page](userguide-images/09-balances.png)

**Balances** shows two totals at the top: **Owed to you** and **You owe**. Below them, **Who owes you** and **Who you owe** list each person, newest first. Open a row to see the expenses. A positive amount is money owed to you.

**Pay** and **Mark received** record a payment that already happened outside the app. The app does not move money. You can record the full amount or part of it. History lists those payments. A mistaken payment cannot be undone in the app.

![Record a partial payment](userguide-images/14-settle.png)

Choose **Part of it**, type the amount, then **Mark as paid** and confirm. Whatever you do not record stays outstanding.

## 3.9 Group settings

![Group settings page](userguide-images/10-group-settings.png)

On the group page, choose **Group settings**.

- **Members:** see each person's role. The admin can **Remove** a member. A group's only admin cannot remove themself.
- **Add a member by email:** invite someone new. They show as pending until they accept.
- **Default split:** choose **Even** or **Percentage** for new expenses in this group, then **Save default split**. You can still pick another split on each expense.

**Make admin** is not available yet.

## 3.10 Your settings

![Settings page](userguide-images/11-settings.png)

Open the account menu (your initial, top right) and choose **Settings**.

- **Profile:** change your name and choose **Save changes**. Choose a photo (JPEG, PNG or WebP, up to 2 MB) to set your picture; the app crops it square. Only you can see the file.
- **Email:** enter a new email. The change takes effect only after you enter the verification code.
- **Password:** enter your current password, then the new one. Changing it ends every session you have open, so you log in again with the new password.
- **Notifications:** choose which events you want to hear about, then **Save notification choices**.

To log out, open the account menu and choose **Log out**.

## 3.11 On your phone

<p>
  <img src="userguide-images/12-phone-group.png" alt="Group page on a phone" width="260">
  &nbsp;
  <img src="userguide-images/13-phone-balances.png" alt="Balances on a phone" width="260">
</p>

Every page fits a phone screen without sideways scrolling. On a phone, **Add expense** in the top bar becomes a **+** button, and buttons are sized for fingers.

## 3.12 Scan a receipt, review it, and delete the picture

Upload from Home. The file has to be a JPEG or a PDF. The app stores it, and the reader that starts with the backend picks it up (section 2.4.1). The receipt then moves from uploaded, to reading, to read. A JPEG is read by Cole's model when his PC is on. A PDF, or a JPEG his PC cannot read, needs the optional Haiku key. Without that key the screen says the read failed, and you can enter the expense by hand. That is different from a file the app refused at upload.

**Review.** On the review screen, fix what was read and pick who shares each item. An item can go to some of the group and not the rest. An item you leave unassigned is left out. The shares on a line have to add up to that line, to the cent. $10.00 across three people is $3.34, $3.33, and $3.33. Cancel saves nothing. Save adds the expense.

**Delete the picture.** The uploader or a group admin can delete the picture after it is no longer uploading or reading. The items stay. A picture nobody confirms is removed after 7 days by `python -m scripts.cleanup_receipt_pictures`, run from `backend/`. Nothing schedules that command, so it does not happen until someone runs it.

The optional Haiku key, if you use one, stays in `receipt-reader/.env`. Do not commit it.

## 3.13 Edit and delete an expense

On the group page or on Balances, the person who added an expense, or a group admin, can edit it. Only a group admin can delete it. Delete asks first. Deleting puts the balances back. A $40.00 expense split $20.00 and $20.00, once deleted, leaves $0.00 between those two people. An expense that came from a scanned receipt opens in the receipt editor instead, where the same two people can change it.

## 3.14 Activity

**Activity** is in the top bar, next to **Balances**. It lists expenses and payments you are part of, newest first. An expense appears if you paid it or you have a share. A payment appears if you paid it or you received it. Someone who is not part of those rows does not see them.

The page does not list membership removals or notifications. Those are not stored.

## 3.15 Site admin

Commerce staff use a separate login at `/admin/login`. A customer account and a wrong password both get the same failure message. A staff account is separate from customer accounts (table `admin_users`). The first one is created with:

```powershell
cd backend
.\.venv\Scripts\python.exe -m scripts.make_site_admin person@example.com
```

The script asks for the new admin's password (8 or more characters, a capital, a symbol) and never prints it. It refuses if an active admin already exists; after that, an admin adds others with the API (section 5).

After login, **Dashboard** shows four counts, in this order: **Uptime**, **Error log** (refused crossings of the admin boundary), **Total users**, and **Flagged issues**. Flagged issues stays at 0 because nothing flags an issue yet. The dashboard does not show an email, a group, or an expense.

A staff session cannot open a customer's groups or expenses. The page for that refusal is **Access denied**. A customer who opens the dashboard gets the same page. Granting or revoking other staff accounts has no button on the dashboard yet; use `POST /admin/users` and `DELETE /admin/users/{id}` (section 5). The last active admin cannot be revoked.

## 3.16 Budgets

**Budgets** is in the top bar. Pick a month and either your own goals or one group. A group admin sets that group's goals. Anyone can set their own. Choose a category and an amount, then **Save goal**.

The bar shows what was spent against the goal. If spending is over the goal, the row says how far over. The expense still saves. A goal is a warning, not a block.

If you change a goal during the current month, the new amount is scored against spending from the first of that month through today. Spending from before the change is included. You cannot change a goal for a month that is already over. A goal for a future month starts on the first of that month.

## 3.17 Monthly report

**Monthly Report** is in the top bar. Pick a group and a month, or a range of months. The page shows spending by category, who paid, and how that compares with each person's share.

If the range has no expenses, the page says **No expenses in this range**. It does not show a broken chart. A range can cover up to 12 months.

## 3.18 Notifications

The bell in the top bar lists notices for the person who is signed in. Nobody else sees that list. While you are on the site, a new notice also appears as a popup. Closing the popup does not mark it read. Opening the text opens the bell. Open **Settings** and use **Notifications** to turn off invites, new expenses, payments, or being removed from a group. The person who made the change is not notified about their own action. Tap a new row to mark it read, or use **Mark all read**.

## 3.19 Recurring bills

On **Add an expense**, turn on **Repeats monthly** and pick a due date. The first expense is saved then. Later months are added by a job, not by the page itself:

```bash
cd backend
python -m scripts.process_recurring_expenses
```

Run it once a day. A bill is added once for a given month. Running the job again the same day does not add a second copy. A due date on the 31st lands on the last day of a shorter month.

## 3.20 Accessibility notes from the Dec 6 review

These three changes are in the app.

- A script-focused status message, receipt error title, or status note shows the same amber outline as the rest of the app.
- While a dialog is open, the rest of the page is marked inert, so a screen reader stays in the dialog. Closing the dialog restores the page. Tab still stays inside the dialog, and Escape still closes it.
- On a phone, the Monthly Report subtitle stays visible and the title can wrap, so a 320px screen does not need sideways scrolling for that heading.

The team ran a keyboard-only and screen-reader pass on Dec 7, and it passed.

---

# 4 What is not built

| Feature | What it would do |
|---|---|
| Staff management on the dashboard | Buttons to grant or revoke other staff. The API already does it (section 5). |
| Make another member a group admin | The **Make admin** button is disabled. A group's only admin cannot leave it. |
| Password reset | A "forgot password" email. |
| Delete my account | Removing an account and deciding what happens to shared expenses. |
| Comments and reactions; spending advice | Cut from this release. |
| Scheduled jobs | The 7-day picture cleanup and recurring bills run when you start them; nothing schedules them. |

---

# 5 API

On your own computer the frontend calls the backend at `http://127.0.0.1:8000`. In development the Vite server proxies `/api` to that host, so the browser calls `/api/...` and the cookie stays on the page origin. The live site serves the pages and `/api` together at https://shared-expense-management-tool.onrender.com. Send the session cookie (`credentials: include`). Amounts are decimal strings.

`POST /auth/login`, `POST /admin/login`, `POST /auth/register`, and `POST /receipts` are rate limited. Too many tries in a minute returns 429 and `Too many requests. Try again later.` The count is kept in that one server process. The local run is one process, so the cap is the real cap. A second worker would keep its own count. The same list is published at `GET /api/docs`.

| Method and path | Who | What it returns |
|---|---|---|
| `POST /auth/register` | Anyone | Creates an account. Password needs 8 characters, a capital letter, and a symbol. |
| `POST /auth/login` | Anyone | Sets the session cookie. A bad email or password is `Invalid email or password.` |
| `POST /auth/logout` | Signed in | Ends the session. A site admin may call this too. |
| `GET /profile` | Customer | The signed-in profile. A site admin is refused. |
| `POST /groups` | Customer | Creates a group. |
| `GET /groups` | Customer | Groups the caller belongs to. |
| `POST /expenses` | Customer | Adds an expense and its split. |
| `GET /groups/{id}/expenses` | Accepted member | Expenses in that group. |
| `GET /balances` | Customer | What the caller is owed and what they owe. |
| `POST /groups/{id}/settlements` | Accepted member | Records a payment made outside the app. |
| `POST /receipts` | Accepted member | Stores a JPEG or PDF. The reader thread, not this request, reads it. |
| `GET /activity` | Customer | Expenses and payments the caller is part of. |
| `GET /notifications` | Customer | Notices for the caller only. |
| `GET /notifications/unread-count` | Customer | How many of those notices are unread. |
| `PUT /notifications/{id}/read` | Customer | Marks one of the caller's notices read. |
| `PUT /groups/{id}/budgets/{YYYY-MM}/goals/{category}` | Group admin | Sets a goal. Body: `limit_amount`, `effective_on`, optional `per_person`. Does not block expenses. |
| `GET /groups/{id}/budgets/{YYYY-MM}` | Accepted member | Goals, month spending, and whether each goal is over. Optional `as_of`. |
| `GET /budgets/me/{YYYY-MM}` | Customer | The caller's own goals. |
| `GET /groups/{id}/analysis` | Accepted member | Spending for `start_month` or for `start_date` and `end_date`. An empty range returns zeros, not an error. |
| `POST /expenses` with `repeats_monthly` | Customer | Saves the first bill. Later copies come from `python -m scripts.process_recurring_expenses`. |
| `POST /admin/login` | Staff | Same cookie as a customer login. Failure text matches `POST /auth/login`. |
| `GET /admin/summary` | Staff | `uptime_seconds`, `denied_attempts`, `total_users`, `flagged_issues`. No email. |
| `GET /admin/access-log` | Staff | The last refused crossings: actor id, method, path, reason, and time. |
| `GET /admin/users`, `POST /admin/users`, `DELETE /admin/users/{id}` | Staff | List, grant, and revoke staff accounts. The last active admin cannot be revoked. |
| `PUT /expenses/{id}`, `DELETE /expenses/{id}` | Creator or group admin to edit; group admin to delete | Changes or removes an expense and puts balances back. |
| `GET` and `PUT /groups/{id}/split-default` | Accepted member to read; group admin to save | The group's default split. |
| `POST`, `GET`, `DELETE /profile/photo` | Customer | Your own profile photo. |

`GET /users` is gone. A call returns 404.

A site admin who calls a customer route gets 403 and a row in the access log. A customer who calls `/admin` or `/admin/summary` gets the same.

---

# 6 Troubleshooting

| Problem | Why it happens | What to do |
|---|---|---|
| Home lists no groups, but you belong to some | You are looking at a different account, or the backend is not the database that has your groups. Groups come from the server now, not from this browser. | Log in as the right account and check `http://localhost:8000/health`. |
| A receipt stays on "uploaded" or becomes "failed" | The reader starts with the backend. A JPEG is read on Cole's PC, which has to be on and reachable. Without the optional Haiku key there is no fallback. | On your own computer, check the backend terminal for `receipt reader started`. On the live site, Cole's PC has to be on. Upload a JPEG. |
| The live site sits on a loading screen | The free host is waking up. | Wait about a minute and reload https://shared-expense-management-tool.onrender.com. |
| Balances is empty for the sample accounts | The sample-data script may not have been run, or it was run before expenses existed. | For a full snapshot, run `python seed_monthly_report.py --refresh` from `backend/`. For the small sample, run `python seed.py` once on an empty database, or add an expense through the app. |
| You are sent to Log in | You are not logged in, your session expired (after 7 days), or you changed your password. | Log in again. |
| "Password must contain at least one capital letter" or "one symbol" | The password rule: 8 or more characters, a capital letter, a symbol. | Choose a password that meets all three, for example by adding `!` and a capital. |
| The sample logins do not work | The sample data was not loaded, or loaded into a different database. | For the seven demo accounts, run `python seed_monthly_report.py --refresh` and use the passwords in Section 2.5. For the four-account sample, run `python seed.py` once on an empty `shared_expense_dev` database. |
| `seed.py` says "Sample accounts already exist" | The script only runs on an empty database. | Use the accounts that already exist, or recreate the database and run it again. |
| The page says it cannot reach the server | The backend is not running, or is on another port. | Start `uvicorn app.main:app --reload` in `backend/` and check `http://localhost:8000/health`. |
| You opened `http://localhost:8000` and see text instead of the app | Port 8000 is the backend. | Open `http://localhost:5173`. |
| `alembic upgrade head` says "Multiple head revisions" | An old checkout from before the Oct 30 chain was joined. | Pull the current `main` and run the command again. |
| Removing a member who owes money gives no warning | Their rows in `balances` for this group sum to zero. | Check Balances. A nonzero total asks you to confirm. |
| Docker says port 5432 is already in use | Another PostgreSQL is running on your computer. | Stop it, or change the port in `docker-compose.yml` and in `DATABASE_URL`. |
| `pip install` fails on a package | Your Python is not 3.12. | Create the virtual environment with Python 3.12 (`py -3.12` on Windows, `python3.12` on Mac or Linux). |
| PowerShell will not run `npm` | Windows script policy. | Use `npm.cmd install` and `npm.cmd run dev`. |
| **Make admin** does nothing | The button is on the group settings page and is turned off. Promoting a member is not built. | No action needed. |
| A profile photo does not change | The file is not a JPEG, PNG, or WebP, or it is over 2 MB. | On Settings, use **Upload a photo** or **Change photo**. The server crops it to a square. |
| A receipt picture you never confirmed is still there after a week | The cleanup job only runs when started. | From `backend/`, run `python -m scripts.cleanup_receipt_pictures`. |

Still stuck? Open an issue in the GitHub repository with the steps you took, what you expected and what happened, and a screenshot.
