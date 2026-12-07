<div align="center">

# Testing Document and Specification
## Test Reports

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
| Document | Required document 5, part 3 of 3: Test Reports |
| Other parts | [Test Plan](testplan.md) (part 1) · [Test Specification](testspec.md) (part 2) |
| Document owner | Xander McKie |
| Version and date | 2.3, December 7, 2026 |
| Status | Final for delivery. The final automated run is section 2.5, on `main` at `c4bbcd2`. Sections 2.6 and 2.7 record the Dec 7 checks. |

## Revision history

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | Oct 30, 2026 | Xander McKie | Oct 30 test run, as Section 3 of the single Test Documentation file. |
| 1.1 | Nov 16, 2026 | Xander McKie | Moved into its own document in the course template's format: incidents, defects and changes. Added the Nov 16 code check of `main`. |
| 1.2 | Nov 19, 2026 | Xander McKie | Local regression after bringing Iteration 7 onto `main`. Leftovers, stretch no-go, and the ticket comments for this week. |
| 1.3 | Nov 24, 2026 | Xander McKie | Added the Nov 24 local run: frontend 587 passed, temporary reader 32 passed, backend 264 passed and 6 skipped. Specification link fixed to `testspec.md`. |
| 1.4 | Dec 2, 2026 | Xander McKie | Local regression after activity and the admin screens. Stretch stays no-go. `GET /users` (BUG-04) is closed. No server run. |
| 2.0 | Dec 6, 2026 | Xander McKie | Run 5 on `c4bbcd2`: all three suites, the frontend build, security probes, the load check (NFR-PER-01) and a timed rebuild. Every open incident re-tested; all nine closed. Change requests and the not-yet-tested list brought up to date. |
| 2.1 | Dec 7, 2026 | Xander McKie | Section 2.6 (Run 6): frontend suite on `34f4cea`, keyboard and screen-reader pass, 4-device laptop load check, Cole's Qwen accuracy figures, first usability session. Sections 6 and 7 updated. |
| 2.2 | Dec 7, 2026 | Xander McKie | HTTPS on the demo laptop added to Run 6 (TC-SEC-05). Qwen named as the demo reader. Sections 6 and 7 updated. |
| 2.3 | Dec 7, 2026 | Xander McKie | Run 7 (section 2.7): accessibility scan and 390 px check of every screen, User Guide screenshots, npm and pip audits, suites after the fixes. Incident TC-A11Y-01-A (BUG-10) found and closed. Sections 4 to 7 updated. |

## Contents

1. [Introduction](#1-introduction)
2. [Test runs](#2-test-runs)
3. [Incidents](#3-incidents)
4. [Defects](#4-defects)
5. [Changes](#5-changes)
6. [Not yet tested](#6-not-yet-tested)
7. [Summary](#7-summary)

---

## 1 Introduction

This document records the outcome of the system tests run so far. Incidents, defects and the changes that need to be made are presented here formally. They are separate things, but they are kept together in this one document.

It covers seven runs and checks:

- **Run 1, Friday Oct 30, 2026:** the Iteration 5 close-out. A full regression of everything built at the time.
- **Check 2, Monday Nov 16, 2026:** a code check of `main` at `83aaf1f` (Nov 13). It ran no tests, so a fix it found is marked 🔁 (re-test pending), not ✅.
- **Run 3, Nov 19, 2026:** local regression after Iteration 7 reached `main`.
- **Run 4, Dec 2, 2026:** local regression after activity and the site-admin screens.
- **Run 5, Sunday Dec 6, 2026:** the final verification run on the pushed commit `c4bbcd2`, including probes, the load check and a timed rebuild. It is the baseline the other documents cite.
- **Run 6, Monday Dec 7, 2026:** the frontend suite on `34f4cea` and the manual checks: keyboard and screen reader, the load check on the demo laptop, Cole's reader accuracy figures and the first usability session.
- **Run 7, Monday Dec 7, 2026:** an accessibility scan and a 390 px check of every screen, new User Guide screenshots, dependency audits, and the suites after the fixes they led to.

The test cases named here are written out in the [Test Specification](testspec.md). The status marks are defined in the [Test Plan](testplan.md#6-item-passfail-criteria).

---

## 2 Test runs

### 2.1 Run 1: Oct 30, 2026

#### What was run

| Item | Detail |
|---|---|
| Date | Friday Oct 30, 2026 (Iteration 5 close-out) |
| Run by | Xander McKie |
| Code tested | `8c8498e` (`main` before PR #9, the code from Oct 27) and `e72a276` (`main` after PR #9, Mick's Sprint 5 seed, merged Oct 30) |
| Environment | Linux, Python 3.13.17, PostgreSQL 16.15, Node.js 22.23.4, Chromium via Playwright |
| Data | Empty test databases, then the Sprint 5 seed; synthetic accounts only |

Python 3.13 was used here; the README asks for 3.12. All pinned packages installed and every test passed at `8c8498e`, so this did not affect results.

#### Results

| Suite | Code | Tests | Passed | Failed | Time |
|---|---|---|---|---|---|
| Backend (pytest) | `8c8498e` | 120 | 120 | 0 | 36.2 s |
| Backend (pytest) | `e72a276` | 120 | 119 | 1 | 37.7 s |
| Frontend (Vitest) | `e72a276` (frontend unchanged by PR #9) | 302 in 22 files | 302 | 0 | 33.0 s |
| Migrations on an empty database | `8c8498e` | `alembic upgrade head` | ✅ | | |
| Migrations on an empty database | `e72a276` | `alembic upgrade head` | | ❌ "Multiple head revisions" | |
| End-to-end walkthrough, two users | `8c8498e` backend | 8 steps | 8 | 0 | |
| Phone width (390 px) | same | 9 screens | 9 | 0 | |
| Accessibility scan (axe-core, WCAG 2 A/AA) | same | 11 screens | 11 (0 violations) | 0 | |
| Security and data probes | same | 5 checks | 2 | 3 | |

**Pass rate for automated tests on the pre-merge code: 422 of 422 (100%).** On `main` after PR #9, 421 of 422 passed, and the database could not be built from scratch (BUG-01).

#### Backend tests by file

| File | Tests | What it covers |
|---|---|---|
| `test_auth.py` | 16 | Register, login, logout, sessions, password change and rules |
| `test_profile.py` | 16 | Profile view and edit, photo path safety, email change with token |
| `test_expense_validation.py` | 19 | Expense input rules, membership of payer and participants |
| `test_split_calculator.py` | 18 | Even, custom and percentage splits, rounding, invalid splits |
| `test_events.py` | 11 | Event creation, member rules |
| `test_memberships.py` | 10 | List and remove members, admin rules, balance confirmation (stubbed) |
| `test_invitations.py` | 9 | Invite, accept, decline, duplicates, outsiders |
| `test_groups.py` | 7 | Create group, types, login required |
| `test_expense_integration.py` | 6 | Saving to the database, netting, per-group balances, rollback |
| `test_expenses.py` | 5 | Expense routes, login and membership required |
| `test_balance_routes.py` | 2 | Balances need login and stay private |
| `test_health.py` | 1 | Health check |
| **Total** | **120** | |

#### Frontend tests by file

| File | Tests | File | Tests |
|---|---|---|---|
| `addExpense.test.jsx` | 36 | `forms.test.jsx` | 14 |
| `splits.test.js` | 32 | `invites.test.jsx` | 14 |
| `settings.test.jsx` | 26 | `auth.test.js` | 13 |
| `groupSettings.test.jsx` | 18 | `routeGuard.test.jsx` | 12 |
| `balances.test.jsx` | 17 | `splitDefault.test.js` | 12 |
| `createGroup.test.jsx` | 17 | `balancesLib.test.js` | 10 |
| `createEvent.test.jsx` | 14 | `groups.test.js` | 10 |
| `pageTitle.test.jsx` | 10 | `home.test.jsx` | 9 |
| `groupExpenses.test.jsx` | 8 | `validators.test.js` | 8 |
| `expenseValidators.test.js` | 7 | `expensesApi.test.js` | 6 |
| `splitDefaultPanel.test.jsx` | 6 | `initials.test.js` | 3 |
| | | **Total** | **302** |

#### End-to-end walkthrough

Two browsers, Alice and Bob, against the running app (backend `8c8498e`, frontend `e72a276`, seeded database):

| Step | Result |
|---|---|
| 1. Alice creates "Road Trip" (Group outing) and invites bob@example.com | ✅ Lands on the group page as admin |
| 2. Bob logs in and sees the invitation on Home | ✅ |
| 3. Bob accepts | ✅ Group appears under Your groups without a reload |
| 4. Alice creates the event "Gas stops" for all members | ✅ Listed on the group page |
| 5. Alice adds "Gas", $63.25, even split with Bob | ✅ Preview shows $31.63 (+1¢) and $31.62 |
| 6. Expense saved | ✅ "Expense 'Gas' saved: $63.25 shared by 2 people" |
| 7. Alice opens Balances | ✅ "bob@example.com owes you +$31.62" |
| 8. A guest opens `/balances`, `/groups/3` and an unknown URL | ✅ Sent to `/login` each time |

### 2.2 Check 2: Nov 16, 2026 code check

#### What was checked

| Item | Detail |
|---|---|
| Date | Monday Nov 16, 2026 (start of Iteration 8) |
| Code checked | `83aaf1f` (`main`, Nov 13) |
| Method | Read the code behind each open incident. Listed every commit merged since `e72a276`. Checked the Alembic migration chain for heads without a database. |
| Tests run | None. Every fix below is re-tested at the Iteration 8 kickoff regression (It8-16). |

#### Merged since Oct 30

| Commit | Date | Author | What changed | Effect on testing |
|---|---|---|---|---|
| `80d43c6` | Oct 31 | Lukas | Real balance check on member removal; `GET /groups`, `GET /groups/{id}`, `GET /groups/{id}/events`; `GET` and `PUT /groups/{id}/split-default`; names in balances. Tests added to five backend files. | Fixes BUG-05. Backend half of BUG-06. |
| `a1f1e00` | Nov 1 | Xander | Restored `Expense.created_at`. Joined the Sprint 5 migration to the main chain. New `test_alembic_heads.py`. | Fixes BUG-01 and BUG-02. |
| `8142e31`, `b1a1082` | Nov 3 to 4 | Mick | `receipts` and `receipt_items` tables; group ID on receipts | Needed by TC-RCP cases |
| `2d505a4` | Nov 8 | Lukas | `POST /receipts` (upload with type, size and content checks) and `GET /receipts/{id}`; `test_receipts.py` | TC-RCP-01, 02, 04, 09, 10 ready to run |
| `bf02e10` | Nov 11 | Cole | Upload, reading and error screens; 6 new frontend test files | Same cases, frontend side |
| `e6ed9cb` | Nov 11 | Xander | More tests in `test_auth.py` and `test_receipts.py`; README update | |
| `560e479` | Nov 13 | Mick | Settlements table; item assignments (replacing `item_splits`); `abandoned` receipt status and index; optional event on expenses, with the unused event columns retired | Tables for TC-EXP-16, TC-RCP-06 to 08 and TC-GRP-14. Routes and screens not built yet. |

**Suite sizes reported by teammates.** Lukas's Sprint 5 handoff reports 139 backend tests passing at `80d43c6` on his machine. Cole's Sprint 6 handoff reports 358 frontend tests in 28 files passing at `bf02e10`, up from 302 in 22. Neither number has been confirmed in a recorded run yet; the Iteration 8 kickoff regression confirms both.

**Migration chain.** At `83aaf1f` the chain has one head (`d890a95a86b8`) across 24 revisions.

**Not on `main` yet:** a GitHub Actions workflow, deploy files for the live server, the AI reader, and the Iteration 7 routes and screens (review and assign, settle up, edit and delete, picture deletion).

#### Incident status after the check

| Incident | Oct 30 | Nov 16 |
|---|---|---|
| BUG-01 | ❌ Open | 🔁 Fixed in code (`a1f1e00`) |
| BUG-02 | ❌ Open | 🔁 Fixed in code (`a1f1e00`) |
| BUG-03 | ❌ Open | ❌ Open, no change to `seed.py` |
| BUG-04 | ❌ Open | ❌ Open, `users.py` unchanged |
| BUG-05 | ❌ Open | 🔁 Fixed in code (`80d43c6`) |
| BUG-06 | ❌ Open | ❌ Partly fixed: backend done (`80d43c6`), frontend still uses browser storage |
| BUG-07 | ❌ Open | ❌ Open, planned for Iteration 8 |
| BUG-08 | ❌ Open | ❌ Open, planned for Iteration 10 |
| BUG-09 | ❌ Open | ❌ Open, and one more line is now out of date |

### 2.3 Run 3: Nov 19, 2026

#### What was run

| Item | Detail |
|---|---|
| Date | Thursday Nov 19, 2026 |
| Code | Local `main` fast-forwarded to `origin/main` (`0498ca2`), then `origin/lukas-it7` merged into the working tree and left uncommitted |
| Method | Local suites. There is no deployed URL in the README, so this is not a live server run. |
| Backend | `python -m pytest -q` in `backend`, against `shared_expense_sprint4_test` after `alembic upgrade head` (`7f31b2e4c9a0`) |
| Frontend | `npm test` in `frontend` |

#### Results

| Suite | Result |
|---|---|
| Backend | 264 passed, 6 skipped, 1 existing Starlette and httpx deprecation warning |
| Frontend | 28 files, 358 passed |

The 6 skips are `test_sprint8_pending.py`. They cover going over a goal, the mid-month edit rule, analysis range and empty state, a recurring bill once a month, activity and notifications staying with the people involved, and every blocked admin path. The features are not in this build. A live test would only fail because the feature is missing.

New It7 cases that passed:

| Case | Test |
|---|---|
| $10.00 shared by two of three people. The third person's balance does not move. | `test_ten_dollar_line_shared_by_two_of_three_leaves_the_third_unchanged` |
| Unassigned lines left out | `test_unassigned_item_is_excluded` (already in Lukas's file) |
| $10.00 as 3.34 + 3.33 + 3.33 accepted. 3.33 three times refused and writes nothing. | `test_ten_dollars_across_three_people_accepts_the_extra_cent`, `test_shares_short_one_cent_are_rejected_and_save_nothing` |
| Cancel confirm saves nothing | `test_cancel_confirm_saves_nothing` |
| Delete a $40.00 expense split $20.00 and $20.00 and both balances go back | `test_delete_forty_dollar_split_puts_both_balances_back` |
| $20.00 of a $50.00 debt leaves $30.00 | `test_partial_repayment_updates_balance_and_history` (already in Lukas's file) |
| A settlement that is never submitted leaves the $50.00 | `test_cancelled_settlement_changes_nothing` |
| A member who is not on the debt gets 403 | `test_unrelated_member_cannot_record` (already in Lukas's file) |

#### Monday decisions

Recorded in the Requirements Specification on Nov 19:

- The reader returns store, location, date, each item (name, quantity, price, line total), subtotal, tax, tip, and total.
- "Could not read it" means bad JSON after one retry, a timeout, or no items. If the items do not add up, the app shows a warning and still lets you review.
- Either person on a debt can record a settlement. The other person does not confirm. Both can see it.
- The person who paid, the person who created the expense, and the group admin can edit or delete it.
- Delete receipt picture removes the saved image and keeps the items.
- A picture nobody confirms is kept 7 days, then deleted, and the receipt is marked abandoned.

The mid-month budget edit rule is still open. Retroactive or forward only was not chosen.

#### Iteration 7 leftovers to file in JIRA

I cannot post to JIRA from here. File these:

| Leftover | Why it is still open |
|---|---|
| Edit and delete are still admin-only | The agreed rule is the payer, the creator, and the group admin. Lukas's tests still expect admin-only, so the API was left as it is. |
| No 7 day abandon job | The `abandoned` status exists. Nothing deletes an unconfirmed picture after 7 days. |
| Reader rules are not wired | The field list and the "could not read it" rule are in the spec. The reader is not connected to them. |
| Mid-month budget edit | Still undecided. |
| Activity page, admin login, dashboard, access denied (SCRUM-154) | Not in the repo. Left unbuilt. Cole reviews them when they land. |

#### Stretch goal

No-go this week. Budgets, analysis, and the admin boundary are musts, and they are not in this build. The plan says stretch waits until those are done. Password reset, the formal ADA audit, and group budget goals stay stretch.

#### Comments to paste on the tickets

SCRUM-121: Review math is in from the hand worked numbers. Shared item, skipped item, the extra cent, and cancel. They run against Lukas's confirm route.

SCRUM-122: Delete puts the money back. A partial settle leaves the rest. Cancel leaves the balance alone. A third person gets refused.

SCRUM-153: Merged `lukas-it7` into `main` in the working tree and left the commit for me to make. Regression is local pytest and Vitest. 264 backend passed, 6 skipped. 358 frontend passed. No public server URL in the README, so I did not fake a live run. Decisions are in the requirements spec. Leftovers are in this report for filing. I cannot post to JIRA from here.

SCRUM-154: Pages not built. They are not in the repo, and this pass leaves them until the features exist. Cole still reviews them when they land.

SCRUM-155: Tests are in the tree and skipped. Budgets, analysis, recurring bills, activity, and admin paths are not in this build. A live test would only fail because the feature is missing. Mid-month edit is still open. You did not pick retroactive or forward only.

SCRUM-156: Local regression after the merge. Stretch is no-go this week. Test spec, test report, and user guide cover review, settle, and edit and delete. They do not describe screens we do not have.

### 2.4 Run 4: Dec 2, 2026

Local regression after activity and the site-admin screens. There is no deployed server URL in the README, so this is not a live server run.

| Item | Detail |
|---|---|
| Date | Wednesday Dec 2, 2026 |
| Run by | Xander McKie |
| Database | Local PostgreSQL 16 from `docker compose`, database `shared_expense_dev`. Migration `a8c0e1d2f3b4` applied. |
| Backend | `python -m pytest -q` in `backend/` |
| Frontend | `npm test` in `frontend/` (Vitest) |
| Reader | `pytest` in `temporary-reader/` |

| Suite | Result |
|---|---|
| Backend | 267 passed, 5 skipped, 0 failed. The first full run failed one test because `test_alembic_heads.py` still named the previous head. That pin was updated to `a8c0e1d2f3b4` and the test passed. The other 266 had already passed. |
| Frontend | 37 files, 587 passed, 0 failed |
| Temporary reader | 32 passed, 0 failed. Fake client, no network. |

The 5 skips are still `test_sprint8_pending.py`: going over a goal, the mid-month edit rule, analysis range and empty state, a recurring bill once a month, and notifications. Activity and the admin boundary are no longer in that file. They passed in `test_activity.py` and `test_admin_boundary.py`. `GET /users` returns 404.

#### Stretch goal

No-go. Budgets and analysis are still not in this build, and the plan holds stretch until those musts are done. Password reset, the formal ADA audit, and group budget goals stay stretch. Cole has not signed the activity or admin review.

### 2.5 Run 5: Dec 6, 2026 (final verification on `c4bbcd2`)

The final run for release 1.0. It used a clean clone of `main` at `c4bbcd2`, so every result below can be reproduced from the repository.

| Item | Detail |
|---|---|
| Date | Sunday Dec 6, 2026 |
| Run by | Xander McKie (with Claude running the commands in a cloud workspace) |
| Code | `main` at `c4bbcd2`, clean clone |
| Environment | 2-vCPU Linux workspace; Python 3.13; Node 22; PostgreSQL 16 (local server, not Docker). The README targets Python 3.12; the pinned packages installed and ran on 3.13 without change. |
| Databases | `shared_expense_sprint4_test` for pytest, `shared_expense_dev` for probes and the load check; both migrated from empty to head `f86a0b3c25d7` |
| Data | `seed_monthly_report.py --refresh`: 7 synthetic customers, 3 groups, 2 events, 262 expenses with confirmed receipts, 20 budgets, 79 settlements, 1 site admin |

**Suites**

| Suite | Command | Result |
|---|---|---|
| Backend | `python -m pytest -q` in `backend/` | 376 passed, 0 skipped, 0 failed (46 s) |
| Frontend | `npx vitest run` in `frontend/` | 47 files, 686 passed, 0 failed (63 s) |
| Frontend build | `npm run build` | Succeeded |
| Temporary reader | `python -m pytest -q` in `temporary-reader/` | 40 passed, 0 failed. Fake client, no network. |

**Probes against the running API** (Uvicorn, one worker, demo seed)

| Probe | Expected | Result | Test case |
|---|---|---|---|
| `GET /users` | 404 | 404 | TC-SEC-02 |
| `GET /groups` with no cookie | 401 | 401 | TC-SEC-01 |
| `GET /admin/summary` with no cookie | 401 | 401 | TC-SEC-01 |
| Register with password `alllowercase1` | 422 | 422 | TC-ACC-04 |
| 16 bad logins from one address in a minute | 15 × 401 then 429 with `Retry-After` | 15 × 401, then 429, `Retry-After: 60` | TC-SEC-03 |
| Alice's `GET /balances` after seeding | Not empty | 15 balance rows, net $919.76 | TC-DAT-02 |
| Create an expense with category `Groceries` | Saved and listed as `groceries` | Saved and listed as `groceries` | TC-EXP-02 |
| Group admin removes a member who owes $363.06, no confirmation | 409 with `confirmation_required` | 409, `confirmation_required: true`, balance 363.06 | TC-GRP-10 |
| Secrets: `git grep` for keys and passwords outside tests and seeds; `git ls-files` for `.env` | Nothing found | Nothing found | TC-SEC-04 |

**Load check (TC-PER-01, NFR-PER-01).** `python e2e/loadcheck.py 10 60`: 10 virtual users for 60 seconds, each logging in once and then looping over groups, balances, group expenses, activity, the monthly analysis and one new even-split expense.

| Endpoint | Requests | p50 ms | p95 ms | Max ms |
|---|---|---|---|---|
| `GET /groups` | 509 | 151 | 264 | 385 |
| `GET /balances` | 509 | 197 | 305 | 451 |
| `GET /groups/{id}/expenses` | 509 | 165 | 286 | 423 |
| `GET /activity` | 509 | 159 | 267 | 435 |
| `GET /groups/{id}/analysis` | 509 | 167 | 286 | 397 |
| `POST /expenses` | 509 | 281 | 451 | 717 |
| **All** | **3,054** | **178** | **344** | **717** |

0 errors, 50.9 requests a second. Target met: reads p95 at most 1,000 ms and writes at most 2,000 ms. An earlier run the same day with an inline version of the script gave 2,892 requests, 0 errors, p95 366 ms. The demo laptop will be slower or faster than this workspace, so the check is repeated there before the demo.

**Timed rebuild (TC-DAT-01).** Empty `shared_expense_dev` to head in 0.7 s; `seed_monthly_report.py --refresh` in 4.9 s.

**Result.** Every automated case passes. All nine incidents are closed (section 3). Four manual checks were still open on Dec 6: the receipt accuracy run (TC-RCP-05), the keyboard and screen-reader pass (TC-A11Y-02), the first-time-user test (TC-USE-01) and the load check on the demo laptop. Section 2.6 has their Dec 7 results. HTTPS (TC-SEC-05) does not apply to the local demo.

#### Stretch goal

Final position: the Web API stretch goal is done (`/api/docs`, user guide API section) and AI receipt reading with review is done with the fallback reader. The formal ADA audit is partial. Password reset is deferred. Comments, reactions and advice were cut on Dec 2.

### 2.6 Run 6: December 7, 2026

| Field | Entry |
|---|---|
| Date | Dec 7, 2026 |
| Code | `main` at `34f4cea`, merged into the delivery branch. It adds the Dec 6 accessibility fixes to `c4bbcd2`: the page is inert under an open dialog, script-focused messages show the focus ring, and the report title wraps. Backend and reader code are unchanged. |
| Sources | Frontend suite and build: re-run in the workspace. Manual checks and the HTTPS setup: reported by the team. Reader accuracy: reported by Cole from his own setup. |

| Check | Case | Result |
|---|---|---|
| Frontend suite and build on `34f4cea` | Regression | 686 passed in 47 files; build succeeds |
| Keyboard-only and screen-reader pass | TC-A11Y-02 | Pass |
| Receipt accuracy, tuned local Qwen | TC-RCP-05 | 95.7% on the last tuned run (about 47% untuned); target 90%. Qwen is the demo reader, but its adapter is not in `34f4cea` (Cole commits it Dec 7). Per-condition figures and the scoring rule not reported. |
| Load on the demo laptop | TC-PER-01 | 4 devices at once, pass. Timings not recorded. |
| HTTPS on the demo laptop | TC-SEC-05 | Vite and Uvicorn use a local certificate; `COOKIE_SECURE=true`; the 4 devices connected over HTTPS. Plain-HTTP behavior not reported. |
| First-time-user test | TC-USE-01 | 1 of 5 sessions: under 3 minutes, no help. Sessions 2 to 5 go in a separate usability document. |

**Result.** NFR-PER-01, NFR-A11Y-03 and NFR-A11Y-04 are met. NFR-SEC-01 is met on the laptop except the plain-HTTP check, so TC-SEC-05 is ⚠️. NFR-PER-02 is met on Cole's run but cannot be repeated from the repo until the adapter is committed, so TC-RCP-05 is ⚠️. NFR-USE-01 is not decided until four more sessions run. No new incidents.

### 2.7 Run 7: December 7, 2026 (every screen, audits)

| Field | Entry |
|---|---|
| Date | Dec 7, 2026 |
| Code | `main` at `66bac76`, then the fixes this run led to: `b484d57` (two accessible names) and `39babec` (dependency bumps) |
| Environment | Linux workspace; PostgreSQL 16; Chromium 158 driven by Playwright; axe-core 4.14.0 |
| Data | Empty database migrated to `f86a0b3c25d7`, then `seed_monthly_report.py --refresh`. Two new accounts for the guide walkthrough |
| Screens | 21: log in, register, admin log in; Home, Groups, Create group, a group page, Group settings, New event, Add expense, Balances, Activity, Monthly report, Budgets, Settings, receipt upload, receipt review, receipt edit, the bell menu; admin Dashboard and Access denied |

| Check | Case | Result |
|---|---|---|
| axe-core, WCAG 2.0 and 2.1 A and AA, every screen at 1280 px | TC-A11Y-01 | First pass: one rule, `label-content-name-mismatch` (WCAG 2.5.3, Label in Name), on all 16 signed-in screens (TC-A11Y-01-A). After `b484d57`: 0 violations on 21 screens |
| Every screen at 390 px | TC-CMP-01 | No horizontal scroll on any of the 21 screens; the account avatar ends at 384 px, inside the screen |
| User Guide screenshots | none | 24 images: 01 to 14 retaken with the walkthrough's steps, 15 to 24 added for sections 3.12 to 3.19 (`userguide-images/checklist.md`) |
| `npm audit --omit=dev` | security | 2 high advisories in react-router 7.18.4 (GHSA-2rq8-3rm6-2w8f, GHSA-qhgm-jj2j-75wj). After 7.18.5: none |
| `pip-audit`, backend and reader requirements | security | Backend: 46 known vulnerabilities in Pillow 12.3.0, certifi 2026.7.22 and dnspython 2.8.0. After Pillow 13.0.0, certifi 2026.10.18 and dnspython 2.9.2: none. Reader: none |
| Backend suite on the new packages | regression | 376 passed, 0 failed |
| Frontend suite and build after both fixes | regression | 47 files, 687 passed (one new test for the 99+ name), build succeeds |
| Selenium walkthrough (`e2e/test_user_guide.py`) | none | Not run here: in this workspace's headless Chrome 158 the window and the page viewport differ, so clicks land below the viewport. The same steps passed in Playwright. Re-run it on a team laptop |
| Picture cleanup on the demo laptop | TC-RCP-11 | Run by hand by Mick (team-reported), closing Requirements Q-009 |

**Result.** NFR-A11Y-02 and NFR-CMP-01 are met on every screen. The security check against the OWASP Top 10 is in Architecture 13.3. One new incident, found and closed the same day.

---

## 3 Incidents

This section defines the incidents found while testing the system. It grows as more are found. Each Incident ID is the test case it ties to plus a letter, so TC-SEC-02-A is the first incident from test case TC-SEC-02. The JIRA bug number is shown with it. BUG-09 came from a document review, not a test case, so it keeps only its bug number.

| Incident ID | Bug | Title | Severity | Owner | Status (Dec 6) |
|---|---|---|---|---|---|
| [TC-DAT-01-A](#tc-dat-01-a-bug-01-two-migration-heads-after-pr-9) | BUG-01 | Two migration heads after PR #9 | Blocker | Mick | ✅ Closed Dec 6. One head; TC-DAT-01 passes. |
| [TC-EXP-13-A](#tc-exp-13-a-bug-02-expense-routes-read-a-removed-column) | BUG-02 | Expense routes read a removed column | Blocker | Mick, Lukas | ✅ Closed Dec 6. TC-EXP-01 and TC-EXP-13 pass. |
| [TC-DAT-02-A](#tc-dat-02-a-bug-03-seed-leaves-balances-empty) | BUG-03 | Seed leaves Balances empty | Major | Mick | ✅ Closed Dec 6. Seeded Balances are filled; TC-DAT-02 passes. |
| [TC-SEC-02-A](#tc-sec-02-a-bug-04-get-users-open-to-anyone) | BUG-04 | `GET /users` open to anyone | Major (security) | Lukas | ✅ Closed Dec 2. The route is gone. `test_user_list_route_is_gone` expects 404. |
| [TC-GRP-10-A](#tc-grp-10-a-bug-05-member-who-owes-money-removed-without-warning) | BUG-05 | Member who owes money removed without warning | Major | Lukas | ✅ Closed Dec 6. Probe against real data returns 409; TC-GRP-10 passes. |
| [TC-GRP-15-A](#tc-grp-15-a-bug-06-group-lists-live-only-in-the-browser) | BUG-06 | Group lists live only in the browser | Major | Lukas, Cole | ✅ Closed Dec 6. The frontend reads `GET /groups`; TC-GRP-15 and TC-EXP-14 pass. |
| [TC-EXP-02-A](#tc-exp-02-a-bug-07-no-category-on-expenses) | BUG-07 | No category on expenses | Major | Mick, Lukas, Cole | ✅ Closed Dec 6. Category saved and listed; TC-EXP-02 passes. |
| [TC-SEC-03-A](#tc-sec-03-a-bug-08-no-rate-limit-on-login) | BUG-08 | No rate limit on login | Major | Lukas | ✅ Closed Dec 6. 16th login gets 429; TC-SEC-03 passes. |
| [BUG-09](#bug-09-readme-out-of-date) | BUG-09 | README out of date | Minor | Xander | ✅ Closed Dec 6. README status section and sprint days corrected. |
| [TC-A11Y-01-A](#tc-a11y-01-a-bug-10-two-control-names-miss-their-visible-text) | BUG-10 | Two control names miss their visible text | Major | Cole | ✅ Closed Dec 7. Fixed in `b484d57`; the rescan reports 0 violations. |

### TC-DAT-01-A (BUG-01): Two migration heads after PR #9

| Field | Entry |
|---|---|
| Incident ID | TC-DAT-01-A |
| Bug | BUG-01 |
| Description | PR #9 added migration `04994c4898a2` on top of an older migration, so the chain had two heads. `alembic upgrade head` failed on an empty database, and `alembic upgrade heads` failed with "column paid_by already exists". |
| Originator | Xander McKie, Tester |
| Discover Date | October 30, 2026 |
| Severity | Blocker |
| Steps Required to Produce Incident | 1. Check out `e72a276`.<br>2. Create an empty database.<br>3. Run `alembic upgrade head`.<br>4. Run `alembic upgrade heads`. |
| Responder | Mick Leinbach, Developer (owner). The fix was committed by Xander McKie. |
| Current Status | Closed Dec 6. Alembic has one head (`f86a0b3c25d7`); an empty database migrates in 0.7 s (TC-DAT-01, run 5). |
| Cause | The new migration named an older revision as its parent instead of the newest one. |
| Resolution | `a1f1e00` joined `04994c4898a2` to the main chain and added `test_alembic_heads::test_alembic_has_a_single_head`, so a second head now fails the suite. On Nov 16 the chain at `83aaf1f` has one head. |
| Addressed Date | November 1, 2026 |
| Creation Phase | Implementation (PR #9, merged Oct 30) |
| Detection Phase | Testing (Oct 30 close-out) |
| Correction Time | 2 days |

### TC-EXP-13-A (BUG-02): Expense routes read a removed column

| Field | Entry |
|---|---|
| Incident ID | TC-EXP-13-A |
| Bug | BUG-02 |
| Description | PR #9 removed `created_at` from the Expense model, but `routes/expenses.py` still read it. Creating an expense and listing a group's expenses raised `AttributeError` (500). |
| Originator | Xander McKie, Tester (found by `test_expense_integration::test_api_lists_expenses_and_balances`) |
| Discover Date | October 30, 2026 |
| Severity | Blocker |
| Steps Required to Produce Incident | 1. Check out `e72a276` and log in as a member of a group.<br>2. Send `POST /expenses` with a valid expense.<br>3. Send `GET /groups/{id}/expenses`. |
| Responder | Mick Leinbach and Lukas Viskovic, Developers (owners). The fix was committed by Xander McKie. |
| Current Status | Closed Dec 6. Expense create and list pass in all 376 backend tests and the load check (TC-EXP-01, TC-EXP-13, run 5). |
| Cause | A model change was merged without updating the code that reads the field, and without a full test run. |
| Resolution | `a1f1e00` restored `Expense.created_at` and updated `test_expense_integration.py`. |
| Addressed Date | November 1, 2026 |
| Creation Phase | Implementation (PR #9, merged Oct 30) |
| Detection Phase | Testing (Oct 30 close-out) |
| Correction Time | 2 days |

### TC-DAT-02-A (BUG-03): Seed leaves Balances empty

| Field | Entry |
|---|---|
| Incident ID | TC-DAT-02-A |
| Bug | BUG-03 |
| Description | The seed adds 9 expenses and 24 splits but no balance rows, so Balances is empty for every demo account. |
| Originator | Xander McKie, Tester |
| Discover Date | October 30, 2026 |
| Severity | Major |
| Steps Required to Produce Incident | 1. Build an empty database and run the seed (TC-DAT-01).<br>2. Log in as Alice.<br>3. Open Balances. |
| Responder | Mick Leinbach, Developer |
| Current Status | Closed Dec 6. Both seeds now write balances (`test_seed_updates_balances`); Alice's Balances show 15 rows after `seed_monthly_report.py` (run 5). |
| Cause | `seed.py` writes expense and split rows directly instead of going through the expense save service, so the balance rows the API would write are never made. |
| Resolution | Planned: create the seed expenses through `create_expense_transaction` in `expense_persistence`, the same path `POST /expenses` uses. |
| Addressed Date | TBD (was planned for Iteration 6) |
| Creation Phase | Implementation (Sprint 5 seed, PR #9) |
| Detection Phase | Testing (Oct 30 close-out) |
| Correction Time | TBD |

### TC-SEC-02-A (BUG-04): GET /users open to anyone

| Field | Entry |
|---|---|
| Incident ID | TC-SEC-02-A |
| Bug | BUG-04 |
| Description | `GET /users` needs no login and returns every user's ID and email. |
| Originator | Xander McKie, Tester |
| Discover Date | October 30, 2026 |
| Severity | Major (security) |
| Steps Required to Produce Incident | 1. With no session, send `GET /users`. |
| Responder | Lukas Viskovic, Developer |
| Current Status | Closed Dec 2. The route file is gone. `GET /users` returns 404. `test_admin_boundary::test_user_list_route_is_gone`. |
| Cause | The route had no login check. No screen in the frontend calls it. |
| Resolution | Removed. Nothing in the frontend called it. |
| Addressed Date | December 2, 2026 |
| Creation Phase | Implementation |
| Detection Phase | Testing (Oct 30 security probes) |
| Correction Time | TBD |

### TC-GRP-10-A (BUG-05): Member who owes money removed without warning

| Field | Entry |
|---|---|
| Incident ID | TC-GRP-10-A |
| Bug | BUG-05 |
| Description | `get_member_balance()` in `memberships.py` always returned 0, so a member who owed money was removed with no warning. The unit tests stubbed a $25 balance, so they passed. |
| Originator | Xander McKie, Tester |
| Discover Date | October 30, 2026 |
| Severity | Major |
| Steps Required to Produce Incident | 1. Do TC-EXP-01, so Bob owes Alice $31.62 in Road Trip.<br>2. As Alice, send `DELETE /groups/{id}/members/{bob_id}` without confirming. |
| Responder | Lukas Viskovic, Developer |
| Current Status | Closed Dec 6. The probe against seeded data returned 409 with `confirmation_required` for a member owing $363.06 (run 5). |
| Cause | The balance check was a placeholder written before expenses existed. Its tests stubbed the balance, so the placeholder was never exercised. |
| Resolution | `80d43c6` adds up the member's real balance rows in the group. The API answers 409 with the balance and asks for confirmation until the admin sends the request again with `?confirm=true`. The tests now use a real balance row. |
| Addressed Date | October 31, 2026 |
| Creation Phase | Implementation (Iteration 3 groups work) |
| Detection Phase | Testing (Oct 30 probe against real data) |
| Correction Time | 1 day |

### TC-GRP-15-A (BUG-06): Group lists live only in the browser

| Field | Entry |
|---|---|
| Incident ID | TC-GRP-15-A (also affects TC-EXP-14) |
| Bug | BUG-06 |
| Description | There was no `GET /groups`, so the group and event lists and each group's default split lived in the browser. On a new device, Home says "You are not in any groups on this device yet", and a group page opened by link shows "Group" as its name. |
| Originator | Xander McKie, Tester |
| Discover Date | October 30, 2026 |
| Severity | Major |
| Steps Required to Produce Incident | 1. Log in as Bob, who belongs to two groups, in a fresh browser.<br>2. Open Home.<br>3. Open one of his groups by its link. |
| Responder | Lukas Viskovic (backend) and Cole Hanson (frontend), Developers |
| Current Status | Closed Dec 6. Group lists, events and the split default come from the server; no browser storage is used for them (run 5). |
| Cause | The frontend was built before list routes existed and kept the lists in browser storage as a stopgap (`groupCache.js`, `eventCache.js`, `splitDefault.js`). |
| Resolution | Backend: `80d43c6` added `GET /groups`, `GET /groups/{id}`, `GET /groups/{id}/events`, and `GET` and `PUT /groups/{id}/split-default`, with tests. Frontend: planned. Replace the three browser stores with these routes, as Lukas's Sprint 5 handoff describes. Not done at `83aaf1f`. |
| Addressed Date | October 31, 2026 (backend). Frontend TBD. |
| Creation Phase | Implementation (Iterations 3 and 4) |
| Detection Phase | Testing (Oct 30 E2E in a fresh browser) |
| Correction Time | TBD |

### TC-EXP-02-A (BUG-07): No category on expenses

| Field | Entry |
|---|---|
| Incident ID | TC-EXP-02-A |
| Bug | BUG-07 |
| Description | Add Expense and `POST /expenses` have no category, which FR-EXP-01 requires and budgets need. |
| Originator | Xander McKie, Tester |
| Discover Date | October 30, 2026 |
| Severity | Major |
| Steps Required to Produce Incident | 1. Open Add Expense and look for a category field.<br>2. Read the request body that `POST /expenses` accepts. |
| Responder | Mick Leinbach, Lukas Viskovic and Cole Hanson, Developers |
| Current Status | Closed Dec 6. Category is on create, edit, receipt confirm and Add Expense; the probe saved and listed `groceries` (run 5). |
| Cause | Category was scheduled with the budget work in Iteration 8, but FR-EXP-01 asks for it on every expense. |
| Resolution | Planned in Iteration 8: the column (It8-1), the API (It8-7) and the picker (It8-12). The `expenses.category` column already exists with a check that allows only food, rent, entertainment and other. The Iteration 8 proposal is free text up to 30 characters with four suggestions, so It8-1 changes that check if the proposal is accepted. |
| Addressed Date | TBD (Iteration 8) |
| Creation Phase | Planning (scheduled after the expense form was built) |
| Detection Phase | Testing (Oct 30 close-out) |
| Correction Time | TBD |

### TC-SEC-03-A (BUG-08): No rate limit on login

| Field | Entry |
|---|---|
| Incident ID | TC-SEC-03-A |
| Bug | BUG-08 |
| Description | There is no rate limiting on login. 25 wrong passwords in a row were all answered 401. |
| Originator | Xander McKie, Tester |
| Discover Date | October 30, 2026 |
| Severity | Major |
| Steps Required to Produce Incident | 1. Send `POST /auth/login` for `alice@example.com` with a wrong password 25 times in a row. |
| Responder | Lukas Viskovic, Developer |
| Current Status | Closed Dec 6. Login, admin login, registration and upload are rate-limited; the 16th login got 429 with `Retry-After: 60` (run 5). |
| Cause | Not built yet. It is scheduled with the security work. |
| Resolution | Planned: rate limiting on login, register and receipt upload (It10-1). |
| Addressed Date | TBD (Iteration 10) |
| Creation Phase | Implementation (not yet built) |
| Detection Phase | Testing (Oct 30 security probes) |
| Correction Time | TBD |

### BUG-09: README out of date

| Field | Entry |
|---|---|
| Incident ID | BUG-09 (document review; no test case) |
| Bug | BUG-09 |
| Description | The README lists `JWT_SECRET` (the app reads `EMAIL_VERIFICATION_SECRET`), calls expenses and balances "planned", shows an old project tree, and says sprints run Monday to Sunday. |
| Originator | Xander McKie, Tester |
| Discover Date | October 30, 2026 |
| Severity | Minor |
| Steps Required to Produce Incident | 1. Read the README next to `backend/.env.example` and the code on `main`. |
| Responder | Xander McKie |
| Current Status | Closed Dec 6. The README lists `EMAIL_VERIFICATION_SECRET`, says sprints run Monday to Friday, and its built-versus-planned section matches `c4bbcd2`. |
| Cause | The README was not updated as features landed. |
| Resolution | Planned: see the change request in Section 5.1. |
| Addressed Date | TBD |
| Creation Phase | Documentation |
| Detection Phase | Review (Oct 30) |
| Correction Time | TBD |

### TC-A11Y-01-A (BUG-10): Two control names miss their visible text

| Field | Entry |
|---|---|
| Incident ID | TC-A11Y-01-A |
| Bug | BUG-10 |
| Description | WCAG 2.5.3 (Label in Name) needs a control's accessible name to contain its visible text. Past 99 unread, the bell badge shows "99+" but the button was named "Notifications, 139 new". The disabled Make admin buttons were named "Make bob@example.com the admin". A speech-control user who says what they see would not reach either. |
| Originator | Xander McKie, Tester (axe-core scan, run 7) |
| Discover Date | December 7, 2026 |
| Severity | Major (NFR-A11Y-02 requires 0 violations) |
| Steps Required to Produce Incident | 1. Load the demo seed and log in as Alice (over 99 notifications).<br>2. Run axe-core with the WCAG 2.1 A tags on any signed-in screen, and on Group settings. |
| Responder | Cole Hanson (owner); the fix was committed by Xander McKie |
| Current Status | Closed Dec 7. The rescan of 21 screens reports 0 violations. |
| Cause | The Oct 30 scan used the WCAG 2.0 tags only, and the bell badge cap was added later. |
| Resolution | `b484d57`: the bell name uses the same "99+" text as the badge, and the button is named "Make admin: <email>". A test covers the 99+ case. |
| Addressed Date | December 7, 2026 |
| Creation Phase | Implementation (Sprint 8 to 10 frontend) |
| Detection Phase | Testing (run 7) |
| Correction Time | Same day |

---

## 4 Defects

Every incident so far turned out to be a real defect in the code or the documents. None was a mistake in a test. They fall into five kinds:

| Kind | Incidents | What happened |
|---|---|---|
| A merge broke working code | BUG-01, BUG-02 | PR #9 was merged without a full test run, and it broke `main` the same day. |
| A placeholder was never replaced | BUG-03, BUG-05, BUG-06 | The seed skipped the save service, the balance check was a stub, and the lists lived in the browser. Each one passed its own tests. |
| Security gap | BUG-08 | No rate limit on login. `GET /users` (BUG-04) was removed on Dec 2. |
| Requirement gap | BUG-07 | No category on expenses. |
| Documentation | BUG-09 | The README fell behind the code. |
| Accessibility gap | BUG-10 | Two accessible names missed their visible text; the WCAG 2.1 rules were not in the Oct 30 scan. |

**By severity on Dec 7:**

| Severity | Found | Closed after re-test | Open |
|---|---|---|---|
| Blocker | 2 | 2 | 0 |
| Major | 7 | 7 | 0 |
| Minor | 1 | 1 | 0 |

Every incident from the Oct 30 list is closed after a re-test on Dec 6. No new incident was found in run 5. The lesson that stands: three of the nine (BUG-03, BUG-05, BUG-06) passed their own unit tests while the real path was broken, which is why each Major now has a probe or end-to-end check against real data. Run 7 found one more (BUG-10), closed the same day.

---

## 5 Changes

### 5.1 Change requests

These are the changes the system needed, sent to the developer who owns each one, with the result.

| For | Change needed | Owner | Result |
|---|---|---|---|
| BUG-03 | Seed expenses through the save service so balances are filled | Mick | Done; verified Dec 6 |
| BUG-04 | Remove `GET /users` | Lukas | Done Dec 2; verified Dec 6 |
| BUG-06 | Replace the browser group, event and split-default caches with the server routes | Cole | Done; verified Dec 6 |
| BUG-07 | Category on the expense routes and on Add Expense | Mick, Lukas, Cole | Done; verified Dec 6 |
| BUG-08 | Rate limiting on login, register and receipt upload | Lukas | Done Dec 4; verified Dec 6 |
| BUG-09 | README status, variables and sprint days | Xander | Done Dec 6 |
| OI-26 | Record the pytest and Vitest exception | Xander | Done: Requirements CHG-010, Architecture ADR-04, Charter amendment 1.1 |
| Process | GitHub Actions running all suites on every pull request; it would have caught BUG-01 and BUG-02 before the merge | Xander | Not done. Recommended for any work after delivery. |

### 5.2 Changes verified by a test run

| Change | When | Verified by |
|---|---|---|
| Server-side password rule (8 characters, a capital letter, a symbol) on register and password change | Oct 9, Lukas | TC-ACC-04 and 3 rejection tests |
| Group type names aligned between database and app (`roommate`, `partner`, `family`, `outing`) | Migration `6e590a5f2830` | `test_all_valid_group_types` (4) |
| Seed uses real password hashes, so demo logins work | Sprint 4 and 5, Mick | Logged in as all four seed accounts |
| Expense save is all or nothing | Sprint 4, Lukas | `test_failed_balance_update_rolls_back_expense` |
| Opposite debts net into one balance | Sprint 4, Lukas | `test_opposite_debts_are_netted` |
| `GET /users` removed (BUG-04) | Dec 2 | `test_user_list_route_is_gone` |
| Activity lists only the caller's expenses and payments | Dec 2 | `test_activity_is_private_to_the_people_involved` |
| Admin login, four counts, and the blocked paths | Dec 2 | `test_every_blocked_admin_path` |
| Migration chain single head; receipt branches merged (BUG-01) | Dec 4 | TC-DAT-01, run 5 |
| Seeds write balances (BUG-03) | Dec 4 | `test_seed_updates_balances`, probe in run 5 |
| Real balance check on removal (BUG-05) | Oct 31 | Probe in run 5 |
| Server group lists and split default used by the frontend (BUG-06) | Nov 24 | TC-GRP-15, TC-EXP-14, run 5 |
| Category on expenses (BUG-07) | Dec 4 | `test_it8_category_analysis`, probe in run 5 |
| Rate limiting (BUG-08) | Dec 4 | `test_it10_rate_limit`, probe in run 5 |
| Route-authorization regression test | Dec 4 | TC-SEC-06 |
| 7-day picture cleanup job | Dec 4 | TC-RCP-11 |
| Grant and revoke site admins | Dec 4 | TC-ADM-04 |
| Creator may edit an expense; delete stays admin-only | Dec 6 | TC-EXP-18 |
| Profile photo upload | Dec 6 | TC-ACC-17 |
| Bell and Make admin names include their visible text (BUG-10) | Dec 7 | TC-A11Y-01, run 7 |
| Dependency bumps: react-router-dom 7.18.5, Pillow 13.0.0, certifi 2026.10.18, dnspython 2.9.2 | Dec 7 | `npm audit`, `pip-audit`, backend 376 and frontend 687, run 7 |

### 5.3 Changes waiting for a re-test

None. Every change listed on Nov 16 was re-tested in run 5 (section 2.5).

---

## 6 Not yet tested

Open on Dec 7, each with an owner:

| Check | Test case | Owner | Why it is open |
|---|---|---|---|
| Accuracy run from the repo once the Qwen adapter is committed | TC-RCP-05 | Cole, Xander | Cole's 95.7% run used his setup; the adapter is not in `34f4cea`, and per-condition figures were not reported |
| Reader tests for the Qwen adapter | none yet | Cole | The adapter lands Dec 7; the 40 reader tests cover the Haiku path only |
| Plain HTTP to the demo laptop redirects or gets no answer | TC-SEC-05 | Xander | Not reported Dec 7 |
| Selenium walkthrough on a team laptop | none | Xander | It could not run in the workspace (run 7); the same steps passed in Playwright |
| First-time-user test, sessions 2 to 5 | TC-USE-01 | Xander | 1 of 5 done Dec 7; the rest go in a separate usability document |
| Record the demo video, then one timed Zoom run | none | Team | Video by Dec 9 with the Qwen reader, timed run by Dec 10, presentation Dec 11 (Requirements CHG-018) |

Password reset (TC-ACC-16) is deferred. Sections 6.1 and 6.2 are the earlier local runs, kept as the team recorded them.

### 6.1 Run on November 24, 2026

Local unit tests after merging `frontend-sprint7` onto local `main`. No push. No live receipt was sent to the model.

| Suite | Command | Result |
|---|---|---|
| Frontend | `npm test` from `frontend/` (Vitest) | 37 files, 587 passed, 0 failed |
| Temporary reader | `pytest` from `temporary-reader/` | 32 passed, 0 failed. Fake client, no network. The default request is `claude-haiku-5-5`, effort `medium`, thinking `disabled`. |
| Backend | `pytest` from `backend/` with Postgres running | 264 passed, 6 skipped, 0 failed. The 6 skips are the Sprint 8 cases. On Windows the receipt privacy test checks that the file was written, and it checks Unix permission bits only on POSIX, because Windows stat() does not report them. |
| Browser walkthrough | `pytest` from `e2e/` with the app on ports 8000 and 5173 | 10 steps passed, 0 failed. Receipt review was not run, because a live read spends the temporary key and there is no sample receipt in the repo. Screenshots are in `userguide-images/`. Checklist: `userguide-images/checklist.md`. 36.06 s. |

The browser check uses Selenium with Chrome or Edge. It does not replace the unit tests above. The Oct 30 run notes still name Playwright because that was the tool recorded for that day.

### 6.2 Run on December 6, 2026

Local suites after merging `frontend-sprint8-10` into local `main` and scoring a mid-month budget edit against the whole month. Nothing was pushed. No live receipt was sent to the model. Postgres was the local database from `backend/scripts/dev-postgres.sh`, migrated to Alembic head `f86a0b3c25d7` before the run.

| Suite | Command | Result |
|---|---|---|
| Backend | `pytest` from `backend/` | 376 passed, 0 skipped, 0 failed |
| Frontend | `npm test` from `frontend/` (Vitest) | 47 files, 686 passed, 0 failed |
| Temporary reader | `pytest` from `temporary-reader/` | 40 passed, 0 failed. Fake client, no network. |

| Check | Result | Test |
|---|---|---|
| Going over a goal does not block the expense | Pass | `test_exceeded_budget_never_blocks_expense` |
| A mid-month edit rescores the whole month | Pass | `test_mid_month_edit_rescores_the_whole_month` |
| Analysis range and empty month | Pass | `test_analysis_metrics_and_date_range`, `test_analysis_empty_invalid_and_private` |
| A recurring bill is added once per due month | Pass | `test_recurring_catchup_and_no_duplicates` |
| Activity and notifications stay with the people involved | Pass | `test_activity_is_private_to_the_people_involved`, `test_expense_activity_and_notifications` |
| Blocked admin paths | Pass | `test_every_blocked_admin_path` |

Stretch is not a go from this run. Comments, reactions, password reset, the live load check, and the two outside-user sessions were not run. Live server regression: not run. Load check result for Xander: blank. First-time users: blank. Rehearsal: blank. Backup video: blank.

Section 2.5 repeats these suites on the pushed commit `c4bbcd2` and adds the probes, the load check and a timed rebuild.

The Dec 6 review did not find a security defect in the merged code. The login limit is one process, which is already how the local server runs. The WCAG recommendations (focus ring on script-focused messages, inert page under a dialog, report subtitle kept, title allowed to wrap) are written in the user guide, section 3.20. They are not in the code yet. The manual screen reader pass was not run. The receipt reader is still Claude Haiku 5.5. The local Qwen model is not connected.

---

## 7 Summary

Testing used automated unit, API and component tests, a reader suite with a fake client, a Selenium walkthrough with two users, phone-width and accessibility scans, probes against real data, a load check and a timed rebuild. Features tested include:

- Registering, logging in and out, sessions, the password rule, password change, profile, email change and profile photo. Test cases: TC-ACC-01 to TC-ACC-15, TC-ACC-17
- Creating groups, inviting, accepting or declining, removing members with the balance check, events and event tags. Test cases: TC-GRP-01 to TC-GRP-15
- Adding expenses, the three split methods, autosplit and the group default, all-or-nothing saves, netting, balances, edit and delete rights, settlements and recurring bills. Test cases: TC-EXP-01 to TC-EXP-18
- Receipt upload, reading with the fallback reader, review and assignment, picture deletion and the 7-day cleanup. Test cases: TC-RCP-01 to TC-RCP-04, TC-RCP-06 to TC-RCP-11
- Budgets, the mid-month rule, and the monthly analysis with its empty state. Test cases: TC-BUD-01 to TC-BUD-03, TC-ANL-01, TC-ANL-02
- Activity, notifications, the site-admin login, counts, blocked paths, and granting and revoking admins. Test cases: TC-SOC-01, TC-SOC-02, TC-ADM-01 to TC-ADM-04
- Login on every protected route, data exposure, rate limits, secrets, HTTPS on the demo laptop, the route-authorization regression and safe error bodies. Test cases: TC-SEC-01 to TC-SEC-07
- Phone width and accessibility scan on every screen, keyboard and screen-reader pass, demo database rebuild, seeded balances, and several users at once (a 10-user script and 4 devices on the demo laptop). Test cases: TC-CMP-01, TC-A11Y-01, TC-A11Y-02, TC-DAT-01, TC-DAT-02, TC-PER-01
- Receipt reading accuracy, measured by Cole on the tuned Qwen reader the demo uses. Test case: TC-RCP-05

History: on Oct 30, all 422 automated tests passed on the pre-merge code and the run found nine incidents (two Blockers, six Majors, one Minor). The Nov 19, Nov 24 and Dec 2 local runs passed with the Sprint 8 cases skipped.

**Final result (Dec 6, `c4bbcd2`):** backend 376 passed, frontend 686 passed, reader 40 passed, with no skips and no failures; the frontend build succeeds; every probe matched; ten simultaneous users ran for 60 seconds with 0 errors and a p95 of 344 ms; an empty database is ready in under 6 seconds. All nine incidents are closed. Of the 86 test cases, 79 pass, 2 pass with a recorded gap (TC-CMP-01, TC-A11Y-01: newer screens not yet scanned), 4 are not run (the manual checks TC-RCP-05, TC-A11Y-02 and TC-USE-01, and the deferred TC-ACC-16), and 1 does not apply to the local demo (TC-SEC-05). By the Test Plan's delivery criteria, the product is ready except for the manual checks listed in section 6.

**Update (Dec 7, `34f4cea`):** the frontend suite passed again (686) on the merged code. The keyboard and screen-reader pass and a 4-device load check on the demo laptop passed, with the laptop serving HTTPS from a local certificate. Cole reported 95.7% accuracy on his tuned Qwen reader, which the demo uses; its adapter is committed Dec 7. One of five usability sessions ran, and that person finished in under 3 minutes without help. Of the 86 test cases, 80 pass, 4 pass with a recorded gap (TC-RCP-05: adapter not in the repo yet; TC-SEC-05: plain-HTTP check not reported; TC-CMP-01 and TC-A11Y-01: newer screens not yet walked through or scanned), and 2 are not finished (TC-USE-01 with 1 of 5 sessions, and the deferred TC-ACC-16). By the Test Plan's delivery criteria, the product is ready; the open items are in section 6.

**Update (Dec 7, run 7):** an axe-core scan of all 21 screens (WCAG 2.0 and 2.1 A and AA) found one rule, fixed the same day; the rescan reports 0 violations. All 21 screens pass at 390 px. npm and pip audits are clean after the dependency bumps, with backend 376 and frontend 687 passing. Of the 86 test cases, 82 pass, 2 pass with a recorded gap (TC-RCP-05: adapter not in the repo yet; TC-SEC-05: plain-HTTP check not reported), and 2 are not finished (TC-USE-01 with 1 of 5 sessions, and the deferred TC-ACC-16).
