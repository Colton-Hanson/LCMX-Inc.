<div align="center">

# Testing Document and Specification
## Test Plan

**Shared Expense Management Tool**

LCMX Inc.<br>
CS 451R Agile Software Engineering Capstone, Fall 2026

Hanson, Colton "Cole"<br>
Leinbach, Mick<br>
McKie, Xander<br>
Viskovic, Lukas

</div>

---

| Field | Entry |
|---|---|
| Document | Required document 5, part 1 of 3: Test Plan |
| Other parts | [Test Specification](testspec.md) (part 2) · [Test Reports](testreports.md) (part 3) |
| Instructor | Shah, Syed Jawad Hussain |
| Sponsor | Commerce Bank mentors |
| Document owner | Xander McKie |
| Version and date | 2.3, December 7, 2026 |
| Status | Final for delivery. Baseline `main` at `34f4cea` (the Dec 6 run was on `c4bbcd2`). Requirement and use case IDs follow [Requirements](projectrequirements.md) v2.0. |

## Revision history

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | Oct 30, 2026 | Xander McKie | First version, as one Test Documentation file (`testdocumentation`): test plan, test cases and the Oct 30 test run. |
| 1.1 | Nov 16, 2026 | Xander McKie | Split into Test Plan, Test Specification and Test Reports to match the course templates. Schedule moved to the Iteration 8 to 10 plan (Thanksgiving week off, feature freeze Nov 20). Recurring bills and notifications added to the items tested. |
| 1.2 | Nov 24, 2026 | Xander McKie | Reader description is the temporary Haiku stand-in. Iteration 7 screens are on local main. Link to the specification file name fixed. |
| 1.3 | Dec 2, 2026 | Xander McKie | Activity and admin are in the schedule as a local regression. Stretch stays no-go. There is no hosted server, so the close-out is not described as a server run. |
| 2.0 | Dec 6, 2026 | Xander McKie | Synchronized with Requirements v2.0 (use case, FR and NFR IDs) and commit `c4bbcd2`. Items tested and the schedule show the Dec 6 run. Pass/fail criteria use the measured NFR targets. Load check script and new test cases (TC-ACC-17, TC-EXP-18, TC-RCP-11, TC-ADM-04, TC-SEC-06, TC-SEC-07) added. OI-26 closed. |
| 2.1 | Dec 7, 2026 | Xander McKie | Dec 7 checks recorded in the items tested and the schedule. NFR-PER-01 threshold names 4 devices on the demo laptop (Requirements CHG-015). |
| 2.2 | Dec 7, 2026 | Xander McKie | TC-SEC-05 is in scope: the demo laptop serves HTTPS on the room network (Requirements CHG-016). Qwen is the demo reader (CHG-017). |
| 2.3 | Dec 7, 2026 | Xander McKie | Schedule: documents and code Dec 7, demo video by Dec 9, presentation on Zoom Dec 11 (Requirements CHG-018). Accessibility and phone-width checks run on every screen. Security level includes the OWASP Top 10 check and dependency audits. |

## Contents

1. [Introduction](#1-introduction)
2. [Terminology](#2-terminology)
3. [Items tested](#3-items-tested)
4. [Items not tested](#4-items-not-tested)
5. [Approach](#5-approach)
6. [Item pass/fail criteria](#6-item-passfail-criteria)
7. [Test deliverables](#7-test-deliverables)
8. [Testing tasks](#8-testing-tasks)
9. [Roles and responsibilities](#9-roles-and-responsibilities)
10. [Schedule](#10-schedule)
11. [How to run the tests](#11-how-to-run-the-tests)

---

## 1 Introduction

This document is the test plan for the Shared Expense Management Tool. The tool is a web app for roommates, partners, families and friends on an outing. They record shared expenses, split them, and see who owes whom. An expense can be entered by hand or read from a receipt by an AI. The app also tracks budgets and shows spending analysis. It never uses real bank data and never moves real money.

The testing in this plan checks that the software meets the [Requirements Specification](projectrequirements.md). It covers accounts and login, groups and invitations, expenses and splits, balances, receipts, settling up, budgets, analysis, activity, notifications and the site-admin boundary. It also covers security, accessibility, phone layout, load and usability. The results tell the team whether each milestone in the [Project Plan](planningdoc.md) (M5 to M8) is met.

The objectives are:

1. Prove every built requirement works as the Requirements say, with an automated test where possible (NFR-QUA-01).
2. Catch a break in the week it happens. The full suite runs at every Friday close-out, not only in the final week.
3. Prove money is right to the cent: every split adds up to its total and leftover cents are shown, never lost (NFR-DAT-04).
4. Prove one user can never read or change another user's data, including site admins (NFR-SEC-07).
5. Prove the app works on a phone and a PC, and with a keyboard and screen reader (NFR-CMP, NFR-A11Y).
6. Measure the performance target (NFR-PER-01), the receipt reading accuracy target (NFR-PER-02) and the usability target (NFR-USE-01).

## 2 Terminology

These terms are used throughout the three test documents. The full glossary is Requirements section 1.4.

| Term | Meaning |
|---|---|
| User (customer) | A person with an account who signs in to the main website. |
| Group | A set of users who share expenses. Every group has one of four types: roommate, partner, family or outing. |
| Group admin | A group member who can remove members, set group goals, save the default split and delete expenses. The person who creates a group is its first admin. |
| Member | A user who has accepted an invitation to a group. |
| Invitation | A request for a registered user to join a group. It stays pending until the invitee accepts or declines. |
| Event | A named subset of a group's members. An expense can be tagged to one event. |
| Expense | An amount one member paid for the group, with a title, a payer and participants. |
| Split | How an expense is divided: evenly, by custom amounts or by percentages. Each person's part is their share. |
| Balance | What one member owes another inside a group, after opposite debts are netted. |
| Settlement (settle up) | A record that one member paid another outside the app. The app moves no money. |
| Receipt | A JPEG photo or PDF a user uploads. The reader turns it into a store, a date, items and amounts. |
| Reader | The process that reads receipts. The demo uses the Qwen reader (Qwen3.5-2B Q4_K_M with RapidOCR) on the laptop; its adapter is committed Dec 7 (Architecture ADR-12). The fallback in `temporary-reader/` calls `claude-haiku-5-5` at medium effort with thinking off. Automated reader tests use a fake client and make no network calls. |
| Site admin | A Commerce Bank staff account in `admin_users`. Sees counts and the refused-access log only. |
| Session | The login cookie that keeps a user signed in. It can expire or be revoked. |
| Close-out | The Friday that ends each one-week iteration, when the full regression runs. |
| Regression run | The backend, reader and frontend suites on the newest `main`, plus the probes and, when the stack is up, the Selenium walkthrough. |
| Probe | A request sent by hand to the running API to check one behavior against real data. |
| Load check | `e2e/loadcheck.py`: N simultaneous signed-in users looping over the core API calls for a fixed time. |
| E2E | End-to-end. A real browser (Selenium) driving the running app. |
| Seed | `seed.py` (four accounts, used by tests) or `seed_monthly_report.py` (seven accounts, three groups, 262 expenses, one site admin; the demo data). |
| Must, Should, Could | Requirement priority, as set in the Requirements. |
| Incident | Something a test found that did not match the expected result. Recorded in the Test Reports. |

## 3 Items tested

Items to be tested, as laid out in the Requirements and the Project Plan, include but are not limited to the list below. Steps and expected results are in the [Test Specification](testspec.md). "Dec 6" means the run on `c4bbcd2` in Test Reports section 2.5.

| Item | Use cases | Test cases | Run in |
|---|---|---|---|
| Ability for a person to register, log in, stay logged in, change their password and log out, with the password rule checked in the browser and on the server | UC-ACC-01, UC-ACC-02 | TC-ACC-01 to TC-ACC-12 | Dec 6 |
| Ability for a user to view and edit their profile, change their email with verification, and upload a profile photo only they can see | UC-ACC-03 | TC-ACC-13 to TC-ACC-15, TC-ACC-17 | Dec 6 |
| Ability for a guest to reach only login and register | UC-GST-01 | TC-ACC-11, TC-SEC-01, TC-SEC-06 | Dec 6 |
| Ability for a user to create a group, invite members by email, and accept or decline an invitation | UC-GRP-01 | TC-GRP-01 to TC-GRP-07, TC-GRP-15 | Dec 6 |
| Ability for a group admin to list and remove members, with a warning when the member still owes money | UC-GRP-02 | TC-GRP-08 to TC-GRP-11 | Dec 6 |
| Ability to create an event for all or some members, and tag an expense to it | UC-GRP-03 | TC-GRP-12 to TC-GRP-14 | Dec 6 |
| Ability to add an expense and split it evenly, by custom amounts or by percentages, with leftover cents shown and a saved group default | UC-EXP-01, UC-EXP-07 | TC-EXP-01 to TC-EXP-10, TC-EXP-13, TC-EXP-14 | Dec 6 |
| Ability to edit an expense (creator or group admin) or delete it (group admin) with balances put back | UC-EXP-05 | TC-EXP-15, TC-EXP-18 | Dec 6 |
| Ability to see balances and settle up in full or in part | UC-SET-01 | TC-EXP-11, TC-EXP-12, TC-EXP-16 | Dec 6 |
| Ability to set a bill to repeat monthly | UC-EXP-06 | TC-EXP-17 | Dec 6 |
| Ability to upload a receipt, have it read, review and assign the items, and delete the picture while keeping the items; unconfirmed pictures expire after 7 days | UC-EXP-04, UC-EXP-02, UC-EXP-03 | TC-RCP-01 to TC-RCP-11 | Dec 6; TC-RCP-05 Dec 7 (Cole's Qwen run, outside the app) |
| Ability to set monthly budget goals by category and see spending against them | UC-BUD-01 | TC-BUD-01 to TC-BUD-03 | Dec 6 |
| Ability to see spending analysis for a month or a date range | UC-ANL-01 | TC-ANL-01, TC-ANL-02 | Dec 6 |
| Ability to see activity and notifications, shown only to the people involved | UC-SOC-01, UC-SOC-02 | TC-SOC-01, TC-SOC-02 | Dec 6 |
| Ability for a site admin to log in on a separate page, see only counts, and grant or revoke other admins, with every crossing blocked and logged | UC-ADM-01, UC-ADM-02 | TC-ADM-01 to TC-ADM-04 | Dec 6 |
| Security: login on every protected route, no exposed user data, rate limits, secrets out of git, safe validation errors, HTTPS where applicable | NFR-SEC-01 to NFR-SEC-08 | TC-SEC-01 to TC-SEC-07 | Dec 6; TC-SEC-05 Dec 7 on the demo laptop |
| Phone layout, automated accessibility scan, screen reader and keyboard use | NFR-CMP, NFR-A11Y | TC-CMP-01, TC-A11Y-01, TC-A11Y-02 | Dec 7 (all three, every screen) |
| Demo database built from empty, and seeded data shown in Balances | NFR-MNT-01, FR-SPL-11 | TC-DAT-01, TC-DAT-02 | Dec 6 |
| Several users at once (a 10-user script and 4 devices on the demo laptop); a first-time user adds an expense unaided | NFR-PER-01, NFR-USE-01 | TC-PER-01, TC-USE-01 | TC-PER-01 Dec 6 and Dec 7; TC-USE-01 1 of 5 sessions |

Every Must use case in Requirements section 4.2 appears above.

## 4 Items not tested

Some features are not part of this testing. Some are outside the product's scope; others were cut or deferred. If one of them is built later, it gets a test case before it can be called done.

**Out of scope for the product:**

- Internal behavior of third-party libraries (FastAPI, React, SQLAlchemy, the Anthropic SDK).
- The model vendor's own quality, beyond our 15-receipt accuracy set.
- Real bank data or real money movement. The product never does either.
- Native mobile apps. The product is a web app.
- Browsers older than the current versions of Chrome, Safari, Firefox and Edge.
- A public host. The demo runs on one laptop, which serves HTTPS to devices on the room network with a local certificate (Requirements CHG-016); TC-SEC-05 covers that.

**Cut or deferred, and not tested:**

- Password reset by email (FR-ACC-11, deferred stretch goal, Q-011). TC-ACC-16 holds its place.
- Comments and emoji reactions (FR-SOC-03) and spending advice (FR-ANL-06), cut at the Dec 2 freeze (CHG-012).
- Account deletion (Q-003, deferred).
- Automated tests for the Qwen reader adapter, which is committed Dec 7 (Requirements CHG-017). Until they exist, the Qwen reader is covered only by Cole's accuracy run (TC-RCP-05).
- Email delivery (not connected; invitations and notifications are in-app).

## 5 Approach

Most testing is automated. Manual testing covers what a person has to judge: the screen reader and keyboard pass, the receipt accuracy run and the first-time-user check. Each test case links to at least one requirement, so a failed case shows which requirement is broken.

Every Friday close-out runs everything, old and new, on the newest `main`. New code can break old features: the Oct 30 run showed one merge breaking two working features the same day (BUG-01 and BUG-02). Unit tests that stub data are backed by a probe or an E2E step against real data, because a stubbed test can pass while the real path fails (BUG-05).

### 5.1 Test levels

| Level | What it checks | Tool | Who writes it |
|---|---|---|---|
| Unit | Pure logic with no database: split calculator, validation, budget, analysis, recurrence, activity and admin rules; frontend validators and money math | pytest, Vitest | Feature owner; Xander reviews |
| API integration | Each route against a real PostgreSQL database: status codes, saved rows, authorization, rollback | pytest + FastAPI `TestClient` | Lukas and Xander |
| Route-authorization regression | Every protected route declares `get_current_user` or `require_site_admin` | pytest (`test_protected_routes_declare_authentication`) | Lukas |
| Frontend component | Each screen renders, validates, calls the right endpoint and handles errors; the backend is mocked | Vitest + React Testing Library + jsdom | Cole and Xander |
| Reader | Request building, strict schema, retry, failure states, preprocessing, call cap | pytest with a fake client (no network) | Cole |
| End-to-end | A real browser against the running app following the user guide | Selenium | Xander |
| Accessibility | WCAG 2 A and AA rules on every screen, then a manual keyboard and screen reader pass | axe-core, NVDA or VoiceOver | Cole and Xander |
| Responsive | No sideways scrolling at 390 px on every screen | Selenium | Xander |
| Security | Login required, data exposure, password rule, rate limits, safe errors, upload limits, secrets, dependency audits; checked against the OWASP Top 10 (Architecture 13.3) | pytest, probes, checklist, `npm audit`, `pip-audit` | Lukas and Xander |
| Load | NFR-PER-01: 4 devices on the demo laptop, plus 10 scripted users for 60 s | Devices on the laptop; `e2e/loadcheck.py` | Mick and Xander |
| Receipt accuracy | Items, prices, store and date from 15 synthetic receipts (clean, crumpled, dim, angled, PDF) | Manual run, logged | Xander and Cole |
| Usability | 5 first-time users add an expense unaided | Observed session, timed | Xander |

### 5.2 Tools and versions

| Tool | Version | Used for |
|---|---|---|
| pytest | 9.1.1 | Backend and reader tests |
| FastAPI `TestClient` (httpx) | FastAPI 0.141.1, httpx 0.28.1 | Calling routes without a running server |
| Vitest | 5.0.3 | Frontend tests (`frontend/tests`) |
| React Testing Library, user-event, jest-dom | 16, 14, 6 | Rendering screens and simulating input |
| jsdom | 24 | Simulated browser for frontend tests |
| Selenium (Chrome or Edge) | 4.36.0 | End-to-end walkthrough, phone-width checks, screenshots |
| axe-core | 4.10.2 (Oct 30), 4.14.0 (Dec 7) | Automated accessibility scan, run in Chromium through Playwright on Dec 7 |
| httpx (asyncio) | 0.28.1 | `e2e/loadcheck.py` |
| PostgreSQL | 16 | `shared_expense_dev` (demo) and `shared_expense_sprint4_test` (tests) |
| GitHub Actions | Not used | Suites run by hand before each merge and at every close-out |
| Jira | n/a | Bug tickets (severity, owner, steps) |

**Test framework note:** the Charter originally named `unittest` (PyUnit). The team uses pytest and Vitest; pytest also runs `unittest`-style tests. The exception is recorded as Requirements CHG-010, Architecture ADR-04 and Charter amendment 1.1 (OI-26 closed).

### 5.3 Test environment and data

- **Local:** Postgres in Docker (`docker compose up -d`) or `backend/scripts/dev-postgres.sh start`; backend on port 8000; frontend on port 5173.
- **Test database:** integration tests run on `shared_expense_sprint4_test`, migrated to head `f86a0b3c25d7`, inside transactions that roll back.
- **Demo:** the presenter laptop with `seed_monthly_report.py --refresh` data (Architecture section 9). It serves HTTPS with a local certificate and runs the Qwen reader. There is no hosted server; regression runs are local.
- **Data:** synthetic only. No real names, cards, receipts or bank details are ever used.
- **Reader:** automated tests use a fake client, so no model calls happen during a test run. A live read is part of the accuracy run only.

## 6 Item pass/fail criteria

The Requirements set the minimum each feature must do and the measurable targets; the Project Plan says what counts as success for each milestone.

A test case **passes** when the actual result matches the expected result in the Test Specification. For money, matching means to the cent. A feature passes when all its test cases pass.

A test case **fails** when any part of the result differs. Each failure is recorded as an incident in the Test Reports, filed in Jira with steps to reproduce, given a severity, and sent to the developer who owns it.

**Measured targets (Requirements section 6):**

| Requirement | Pass threshold |
|---|---|
| NFR-PER-01 | 4 devices at once on the demo laptop with 0 errors; 10 scripted users for 60 s with p95 at most 1 s for reads and at most 2 s for writes, 0 errors |
| NFR-PER-02 | At least 90% of line items fully right on the 15-receipt set |
| NFR-USE-01 | At least 4 of 5 first-time users add an expense within 3 minutes without help |
| NFR-SEC-05 | The 16th login (11th registration, 21st upload) from one address in 60 s gets 429 with `Retry-After` |
| FR-EXP-16 | Files over 10 MB get 413; wrong type, corrupt or over 25 megapixels get 422; nothing stored |
| NFR-A11Y-02 | 0 axe violations per screen |
| NFR-CMP-01 | No horizontal scroll at 390 px |

**Status marks used in all three documents:**

| Mark | Meaning |
|---|---|
| ✅ | Pass |
| ❌ | Fail |
| ⚠️ | Pass with a known gap (an incident or open item is recorded) |
| 🔁 | A fix or the feature was merged after the last test run. Re-test pending. |
| ⏳ | Not run yet |

**Bug severity:**

| Severity | Meaning | Rule |
|---|---|---|
| Blocker | The app or a core flow cannot run, or data is lost | Fixed before any new work |
| Major | A requirement is broken or data is wrong or exposed | Fixed before the iteration's review |
| Minor | Cosmetic, wording or documentation | Goes to the backlog |

Every fix adds a test that fails without it. Xander re-tests and closes the ticket.

**A story is done when** its automated test passes, the full suites still pass, someone other than the author reviewed it, and it runs from the README.

**The product is ready for final delivery when:**

- 100% of backend, reader and frontend tests pass on `main`. Met Dec 6 (376, 40, 686).
- No open Blocker or Major bugs. Met Dec 6.
- Every Must requirement has at least one passing test case. Met Dec 6, except the measured-only NFRs listed below.
- The security checklist is complete. Met Dec 6 (Architecture 13.1).
- The load check, receipt accuracy run, usability test and manual accessibility pass are logged in the Test Reports. Load check met Dec 6 (script) and Dec 7 (4 devices on the demo laptop). Keyboard and screen-reader pass met Dec 7. The accuracy target was met on Cole's Qwen run, outside the app. The usability test has 1 of 5 sessions; the rest go in a separate usability document.

## 7 Test deliverables

Besides this Test Plan, the test deliverables are:

- **[Test Specification](testspec.md):** every test case, with its purpose, starting conditions, test data, steps and expected results.
- **[Test Reports](testreports.md):** the results of each run, made up of incidents, defects and changes.
- **Automated tests:** `backend/tests` (41 files), `frontend/tests` (47 files), `temporary-reader/tests` (3 files), run with the commands in section 11.
- **`e2e/`:** the Selenium walkthrough and `loadcheck.py`.
- **Jira bug tickets:** one per incident, with severity, owner and steps.
- **Hardening records:** the load check output, the receipt accuracy log, the usability notes and the accessibility findings, each summarized in the Test Reports.

## 8 Testing tasks

| Deliverable | Activities | Owner | When |
|---|---|---|---|
| Test Plan | Analyze the requirements for each feature. Decide what can and cannot be tested. Choose the approach and tools. Estimate the effort (Team Effort Estimation). Set the testing schedule. | Xander | Iteration 5; updated each close-out; final Dec 6 |
| Test Specification | Analyze the requirements. Write a test case for every testable feature in this plan, with data, steps and expected results. Link each case to its automated test and its requirement IDs. | Xander, with each feature owner | Before or with each feature |
| Test Reports | Run the test cases at each close-out. Record incidents and defects. Set each one's severity. Decide what must change in the system. File change requests in Jira for the developer. Re-test fixes and close tickets. | Xander | Every Friday close-out; final run Dec 6 |

## 9 Roles and responsibilities

| Person | Testing responsibility |
|---|---|
| Xander McKie | Owns the three test documents, the regression run at every close-out, end-to-end, accessibility and usability runs, the receipt accuracy set, the load check run and the final test report |
| Lukas Viskovic | API tests for every backend route; route-authorization regression; security checklist and fixes |
| Cole Hanson | Component tests for every screen; reader tests with a fake client; screen reader and keyboard pass |
| Mick Leinbach | Migrations run cleanly on an empty database; single-head test; seeds work; load check on the demo laptop |

Testing time is part of each person's hours in the Team Effort Estimation.

## 10 Schedule

Feature freeze was Wednesday Dec 2; hardening ran to Dec 6; delivery is Monday Dec 7 (Requirements CHG-007).

| When | Test activity | Status on Dec 6 |
|---|---|---|
| Every pull request | All three suites run by hand before merging | Ongoing |
| Every Friday close-out | Full regression; failures filed as Jira bugs | Ongoing |
| Iteration 5 (Oct 26 to 30) | First full regression, E2E walkthrough, phone width, accessibility scan, security probes | Done Oct 30 |
| Iteration 6 (Nov 2 to 6) | Upload tests; reader tests with a fake client; 15-receipt test set built | Done (reader landed Nov 21) |
| Iteration 7 (Nov 9 to 13) | Review math, settlement, receipt picture deletion | Done Nov 19 to 24 |
| Iteration 8 (Nov 16 to 20) | Budgets, analysis, recurring bills, notifications | Done; passed Dec 6 |
| Iteration 9 (Nov 23 to 27) | Admin boundary and activity | Done Dec 2 |
| Iteration 10 (Nov 30 to Dec 4) | Security audit (rate limits, route-authorization regression, upload limits), load check, full test pass and final report | Done Dec 6 (Test Reports 2.5) |
| Before the demo (Dec 6 to 7) | Load check on the demo laptop; receipt accuracy run; usability test; keyboard and screen reader pass | Done Dec 7, except usability sessions 2 to 5 and an accuracy run through the app |
| Monday Dec 7 | Documents and source delivered. Accessibility scan and 390 px check of every screen, dependency audits, User Guide screenshots | Done (Test Reports 2.7) |
| By Wednesday Dec 9 | Record the demo video with the Qwen reader; re-run all suites after the Qwen commit | Planned |
| Friday Dec 11 | Final presentation on Zoom, slot 4 | Planned |

## 11 How to run the tests

**Backend** (Postgres running and migrated; from `backend/` with the virtualenv active):

```bash
# One-time: create and migrate the database the integration tests use
createdb -h localhost -U postgres shared_expense_sprint4_test
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/shared_expense_sprint4_test alembic upgrade head

python -m pytest -q
```

**Temporary reader** (no database and no network; from `temporary-reader/` after `py -3.12 -m venv .venv` and `pip install -r requirements.txt`):

```bash
.venv\Scripts\python.exe -m pytest -q
```

**Frontend** (no database needed; from `frontend/`, and on Windows use a path whose drive letter is upper case):

```bash
npm install
npm test
```

**Browser walkthrough** (database, backend on port 8000, and frontend on port 5173 already running; from `e2e/`):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -q
```

The browser check uses Selenium. It does not replace the unit tests. It saves the user-guide screenshots and writes `userguide-images/checklist.md`. Receipt review is not part of this run.

**Load check** (database seeded with `python seed_monthly_report.py --refresh`, backend on port 8000 with one worker; from the repository root with the backend virtual environment active):

```bash
python e2e/loadcheck.py 10 60
```

It prints requests, errors and p50, p95 and max per endpoint. Pass: 0 errors, p95 at most 1000 ms for reads and 2000 ms for `POST /expenses` (NFR-PER-01). Restart the backend first: the login rate limit allows 15 logins a minute per address, and the script logs in 10 users.

A unit-test run is green only when the backend, temporary reader, and frontend commands finish with zero failures. The browser walkthrough and the load check are separate checks.
