# Requirements Specification: Shared Expense Management Tool

*CS451R Agile Software Engineering Capstone, Fall 2026*

| Field | Entry |
|---|---|
| Product | Shared Expense Management Tool |
| Team | Colton "Cole" Hanson, Mick Leinbach, Lukas Viskovic, Xander McKie |
| Document owner | Xander McKie |
| Instructor | Prof. Jawad |
| Sponsor | Commerce Bank |
| Version and date | 1.4 Draft, December 6, 2026 |
| Status | Draft. Identifiers match [testspec.md](testspec.md). Hours and the Dec 2 versus Dec 7 delivery date are not changed here. |

## Revision history

| Version | Date | Author | Summary |
|---|---|---|---|
| 1.0 | Sep 16, 2026 | Cole, Mick, Xander, Lukas | First use cases |
| 1.1 | Nov 19, 2026 | Xander McKie | Nov 19 decisions recorded on the existing use cases |
| 1.2 | Nov 24, 2026 | Xander McKie | Status note for what is in the repository |
| 1.3 | Dec 2, 2026 | Xander McKie | Template sections, stable IDs, testable statements. Create Account and Login are separate use cases. |
| 1.4 | Dec 6, 2026 | Xander McKie | OI-31 names the pending local reader. The 7 day cleanup command is in the repo and is not scheduled. |

## 1 Purpose

This document says what the product must do so a test can pass or fail. It does not describe how the code is arranged. That is [systemarchitecture.md](systemarchitecture.md).

## 2 Scope

In scope: accounts, groups, events, manual expenses, splits, balances, receipt upload and review, settlements that record a payment made outside the app, an activity list of those expenses and settlements, and a site-admin login that shows counts only.

Out of scope: bank access, moving real money, a native mobile app, a CMS, spending advice, comments, and blocking an expense because a budget goal was passed.

Not in this build, and not claimed as done: budgets, monthly analysis, recurring bills, notifications, the 7 day receipt cleanup job, password reset, and granting or revoking other site admins from the dashboard.

## 3 Stakeholders

| Who | Interest |
|---|---|
| Commerce Bank | Sponsor. Staff may see site counts and must not see a customer's data. |
| Prof. Jawad | Instructor. Receives the course documents and the demo. |
| People who share costs | Customers. They record expenses and see only what they are part of. |
| The team | Builds and tests the product. |

## 4 Actors

| Actor | What they can do |
|---|---|
| Guest | Login and register only. |
| Customer | Their own groups, expenses, balances, receipts, and activity. |
| Group admin | A customer who can remove members and, in the current API, edit or delete an expense. |
| Site admin | A Commerce staff account in `site_admins`. Counts only. No customer data. |

## 5 Product context

A customer records a shared expense, splits it, and sees who owes whom. A receipt may be read by the temporary reader in `temporary-reader/`, then a person checks the items before anything is saved to a balance. The app does not pay anyone. A site admin watches the service, not the customers.

## 6 Assumptions

- The four demo accounts are synthetic. No real bank customer data is used.
- JPEG and PDF are the receipt types the app accepts. A size limit is not set (OI-30).
- The password rule is 8 characters, one capital letter, and one symbol, checked in the browser and on the server.
- pytest and Vitest are the test tools. The Charter names unittest. That exception is OI-26.
- A receipt accuracy percent, a response-time target, a simultaneous-user count, and a usability-test rate are not set. They stay open rather than being invented.

## 7 Use-case model

| ID | Name | Priority | In this build | Tests |
|---|---|---|---|---|
| UC-ACC-01 | Create account | Must | Yes | TC-ACC-01 to TC-ACC-05 |
| UC-ACC-02 | Log in | Must | Yes | TC-ACC-06 to TC-ACC-08 |
| UC-GRP-01 | Create group and invite | Must | Yes | TC-GRP-01 to TC-GRP-07 |
| UC-GRP-02 | Add or remove a member | Must | Yes | TC-GRP-08 to TC-GRP-11 |
| UC-GRP-03 | Create an event | Must | Yes | TC-GRP-12 to TC-GRP-15 |
| UC-EXP-01 | Add an expense and split it | Must | Yes | TC-EXP-01 to TC-EXP-14 |
| UC-EXP-02 | Review a receipt and assign items | Must | Yes | TC-RCP-01 to TC-RCP-10 |
| UC-EXP-03 | Delete a receipt picture | Should | Yes, except the 7 day job | TC-RCP picture cases |
| UC-SET-01 | Settle up | Must | Yes | Settlement tests |
| UC-SOC-01 | See activity | Must | Yes, expenses and settlements only | `test_activity.py` |
| UC-ADM-01 | Site admin login and dashboard | Must | Yes, except granting other admins | `test_admin_boundary.py` |
| UC-BUD-01 | Set a budget goal | Must | Yes. Going over a goal does not block the expense. A mid-month edit rescores the whole month (OI-12). | `test_it8_budget_api.py` |
| UC-ANL-01 | See monthly analysis | Must | Yes. A month with no expenses returns zeros, and the report page says there are no expenses in that range. | `test_it8_analysis_api.py` |
| UC-GST-01 | Guest is kept on login | Must | Yes | TC-SEC-01 |

### UC-ACC-01 Create account

| Field | Entry |
|---|---|
| Goal | A new person gets an account and lands on Home. |
| Trigger | The person chooses Create an account. |
| Priority | Must |
| Owner | Lukas |
| Minimum guarantee | A failed attempt saves no account and does not say which field was wrong beyond the field rules. |
| Success postconditions | The email is stored lowercase, the password is hashed, and a session starts. |
| Related requirements | FR-ACC-01, FR-ACC-02, FR-ACC-03 |
| Acceptance tests | TC-ACC-01 to TC-ACC-05 |

Main flow: enter email, enter a password that meets the rule, enter it again, submit. The app logs the person in and opens Home.

Alternate flows:

1. The email is already registered: the person is told an account may exist and is pointed at login.
2. The password misses the rule: the account is not created.
3. The two passwords differ: the account is not created.

### UC-ACC-02 Log in

| Field | Entry |
|---|---|
| Goal | A returning person opens their own Home. |
| Trigger | The person submits the login form. |
| Priority | Must |
| Owner | Lukas |
| Minimum guarantee | A failure uses one generic message and does not start a session. |
| Success postconditions | A session cookie is set. It lasts until logout or expiry (7 days unless configured otherwise). |
| Related requirements | FR-ACC-04, FR-ACC-05, NFR-SEC-02 |
| Acceptance tests | TC-ACC-06 to TC-ACC-08 |

Main flow: enter email and password, submit, land on Home.

Alternate flows:

1. The email or password is wrong: both cases return "Invalid email or password."
2. The session is missing or expired: protected pages send the person back to login.

### UC-SOC-01 See activity

| Field | Entry |
|---|---|
| Goal | A person sees the expenses and payments they are part of, and nobody else's. |
| Trigger | The person opens Activity. |
| Priority | Must |
| Owner | Cole |
| Minimum guarantee | A person who is not a payer, a split participant, or a settlement party gets an empty list. |
| Success postconditions | The list is newest first and contains no other person's email. |
| Related requirements | FR-SOC-01, NFR-SEC-07 |
| Acceptance tests | `test_activity_is_private_to_the_people_involved` |

Main flow: open Activity. Each row is an expense the person paid or shares, or a settlement they paid or received.

Alternate flows:

1. Nothing qualifies: the page says nothing is here yet.
2. Membership removals and notifications are not listed. They are not stored as history (FR-SOC-02 is not in this build).

Cole has not signed this use case. The code is ready for that review.

### UC-ADM-01 Site admin login and dashboard

| Field | Entry |
|---|---|
| Goal | Commerce staff see site counts and cannot open a customer's data. |
| Trigger | Staff open /admin/login. |
| Priority | Must |
| Owner | Cole |
| Minimum guarantee | A failed login uses the same words as a customer login failure. A refused crossing is stored in `admin_access_log`. |
| Success postconditions | The dashboard shows uptime, the error log (count of refused crossings), total users, and flagged issues. Flagged issues is 0 because nothing flags an issue yet. The payload has no email, group, or expense. |
| Related requirements | FR-ADM-01, FR-ADM-03, FR-ADM-07, NFR-SEC-07 |
| Acceptance tests | `test_every_blocked_admin_path`, `test_user_list_route_is_gone` |

Main flow: a `site_admins` row exists for the account (the script `backend/scripts/make_site_admin.py` inserts it). Staff log in on the admin page, not the customer page. The dashboard opens.

Alternate flows:

1. The password is wrong, or the account is not in `site_admins`: "Invalid email or password."
2. Staff request a customer route: 403, and the attempt is logged.
3. A customer opens an admin route: 403, the attempt is logged, and the browser shows Access denied.
4. Granting or revoking other staff from the dashboard is not in this build (OI-15 remains for the first-account procedure, which the script covers, and OI-31 for extra admin roles).

Cole has not signed this use case.

## 8 Functional requirements

Each statement is true or false in a test. "In this build" says whether the repository does it on Dec 6.

| ID | Statement | Priority | In this build |
|---|---|---|---|
| FR-ACC-01 | A new email and a valid password create one account. | Must | Yes |
| FR-ACC-02 | The email is stored trimmed and lowercase. | Must | Yes |
| FR-ACC-03 | A password must be at least 8 characters and contain one capital letter and one symbol, or registration is rejected. | Must | Yes |
| FR-ACC-04 | Login with a wrong email or a wrong password returns the same error. | Must | Yes |
| FR-ACC-05 | A successful login sets an httpOnly session cookie. | Must | Yes |
| FR-GRP-01 | A signed-in person can create a group and becomes its admin. | Must | Yes |
| FR-GRP-03 | An invite reaches only an email that already has an account. | Must | Yes |
| FR-EXP-01 | An expense has a title, a total in cents, a payer, and one or more participants. | Must | Yes |
| FR-SPL-06 | An even split gives each participant the same share, and one person gets any leftover cent. | Must | Yes |
| FR-SPL-13 | Either person on a debt can record a settlement. The other person does not confirm. | Must | Yes |
| FR-SPL-17 | A settlement records a payment made outside the app. The app moves no money. | Must | Yes |
| FR-SOC-01 | Activity lists only expenses and settlements the caller paid, shared, paid, or received. | Must | Yes |
| FR-SOC-02 | A person can be notified about a change that involves them, and nobody else sees that notice. | Should | Yes |
| FR-ADM-01 | Site staff log in on a separate page and are checked against `site_admins`. | Must | Yes |
| FR-ADM-03 | The dashboard returns only uptime, denied-attempt count, user count, and flagged-issue count. | Must | Yes |
| FR-ADM-07 | A site admin cannot call a customer route, and a customer cannot call an admin route. Each refusal is logged. | Must | Yes |
| FR-BUD-05 | Saving an expense is allowed when the amount is over a budget goal. | Must | Yes |
| FR-BUD-06 | A mid-month goal edit rescores the whole month. Spending from the first of the month through the day you are viewing counts against the limit that is active that day. The edit cannot use a past effective date. | Must | Yes |
| FR-ANL-04 | Analysis for a chosen month shows an empty state when the person has no expenses in that range. | Must | Yes |
| FR-EXP-06 | A recurring bill is added once in a given month, not twice. | Should | Yes |

Other FR-ACC, FR-GRP, FR-EXP, FR-SPL, and FR-RCP identifiers used by [testspec.md](testspec.md) keep the meaning already written on those test cases. This section does not invent a second wording for them.

## 9 Nonfunctional requirements

| ID | Statement | Priority | In this build |
|---|---|---|---|
| NFR-SEC-02 | The server rejects a password that misses FR-ACC-03. The browser check is not the only check. | Must | Yes |
| NFR-SEC-04 | A route that needs a session returns 401 when the cookie is missing. | Must | Yes |
| NFR-SEC-07 | One person cannot read another person's activity, and a site admin cannot read a customer's group or expenses. | Must | Yes |
| NFR-QUA-01 | Every built Must requirement has an automated test that can fail. The tools are pytest and Vitest, not unittest (OI-26). | Must | Yes for what is built |
| NFR-QUA-02 | The user guide describes each built screen, including Activity, admin, and the API list. | Must | Yes |
| NFR-CMP-01 | A page at 390 px wide does not require sideways scrolling. | Must | Checked for the screens in the Selenium walkthrough |
| NFR-A11Y-01 | Form fields have labels, and errors use an alert role. A manual screen-reader pass is still open. | Must | Partial |
| NFR-PER-01 | Behavior under several simultaneous users. No load number is set (OI-32). | Should | No |

## 10 Business rules

| ID | Rule |
|---|---|
| BR-SPL-01 | Money is whole cents. A remainder cent goes to one participant and is flagged. |
| BR-GRP-01 | Only an accepted member uses a group's expenses. Removing a member who still owes asks for confirmation. |
| BR-SET-01 | A settlement never moves money. A mistaken settlement cannot be undone in the app. |
| BR-RCP-01 | A receipt picture that nobody confirms is kept 7 days, then marked abandoned. The job that does the deletion is not built. |
| BR-BUD-01 | Going over a goal does not block the expense. A mid-month edit rescores that whole month (OI-12, closed Dec 6). |
| BR-ADM-01 | Site admin data is counts. Names, emails, groups, and expenses are not site-admin data. |

## 11 Data requirements

| Entity | Owner | Validation | Retention |
|---|---|---|---|
| User | The person | Unique email, hashed password | Kept. Account deletion is OI-22, target not set. |
| Group, membership | The group admin | Type is roommate, partner, family, or outing. Invite status is pending, accepted, or declined. | Kept with the group. |
| Expense, split, balance | The group | Amount greater than 0, at most two decimal places. | Kept. Delete puts balances back. |
| Settlement | The two parties | Amount greater than 0 and not more than the debt. | Kept. No undo. |
| Receipt | The uploader | JPEG or PDF. | Picture may be deleted. Items stay. Unconfirmed picture: BR-RCP-01. |
| Site admin | The operator who runs the script | One row per user id. | Kept until removed in the database. The dashboard does not remove it. |
| Admin access log | The system | Actor id and path. | Kept. No purge is specified. |

External reader contract: the temporary reader polls uploaded receipts, sends the file bytes to `claude-haiku-5-5` with effort medium and thinking disabled, and writes the status back. The API key is only in `temporary-reader/.env`. A bad JSON reply after one retry, a timeout, or no items is a failed read. The caller does not send a customer's password. The replacement Cole is porting is Qwen3.5-2B Q4_K_M (4-bit, LoRA, GPU) with RapidOCR on the CPU (OI-31). It is not connected. He reported about 47% accuracy untuned and 95.7% on the last tuned run. Those figures are his report, not a test in this repo.

## 12 Interface requirements

Customer and staff use the web app. The browser calls `/api`, which the dev server proxies to the backend. The session cookie stays on that origin.

The API list a caller uses is in the user guide. `GET /users` is not an interface. It was removed because it returned every email with no login.

The model call is outbound from the reader process only. There is no bank interface.

## 13 Traceability

| Use case | Story area | Iteration | Code | Test |
|---|---|---|---|---|
| UC-ACC-01, UC-ACC-02 | Accounts | It1, It2 | `backend/app/api/routes/auth.py` | `test_auth.py` |
| UC-GRP-01 to UC-GRP-03 | Groups | It3 | `routes/groups.py`, events | `test_groups`, `test_events` |
| UC-EXP-01 | Expenses | It4 | `routes/expenses.py` | `test_expense_integration.py` |
| UC-EXP-02 | Receipts | It6, It7 | receipts routes, `temporary-reader/` | `test_receipts.py`, reader tests |
| UC-SET-01 | Settle | It7 | `routes/settlements.py` | `test_settlements.py` |
| UC-SOC-01 | Activity | It9, landed Dec 2 | `routes/activity.py`, `ActivityPage.jsx` | `test_activity.py` |
| UC-ADM-01 | Admin | It9, landed Dec 2 | `routes/admin.py`, admin pages | `test_admin_boundary.py` |
| UC-BUD-01 | Budgets | It8, scored Dec 6 | `routes/budgets.py`, `BudgetsPage.jsx` | `test_it8_budget_api.py` |
| UC-ANL-01 | Monthly report | It8, landed with the frontend merge | `routes/analysis.py`, `ReportPage.jsx` | `test_it8_analysis_api.py` |

## 14 Change control

A change to a Must requirement is written here, given the next free ID in that family, and pointed at a test before it is called done. Open questions below are not requirements until a decision closes them.

## 15 Open questions

| ID | Question | Owner | Target |
|---|---|---|---|
| OI-13 | Which aggregates, if any, are still customer data. The dashboard shipped with four counts and nothing else. | Lukas | Not set |
| OI-15 | Extra admin roles (read-only staff versus someone who can revoke admins). | Team | Not set |
| OI-22 | Account deletion and what happens to old expenses. | Team | Not set |
| OI-26 | Charter names unittest. The repo uses pytest and Vitest. | Xander | Recorded, not reopened |
| OI-30 | Maximum receipt file size. | Mick | Not set |
| OI-31 | Production reader versus the temporary process. The chosen reader is Qwen3.5-2B Q4_K_M (4-bit, LoRA, GPU) with RapidOCR on the CPU. Cole is porting it. The temporary process still calls `claude-haiku-5-5`. | Cole | Port pending |
| OI-32 | Simultaneous-user load target and usability-test success rate. | Xander | Not set |

OI-12 is closed. On Dec 6 the team chose whole-month rescoring. The limit active on the day you are viewing applies to spending from the first of that month through that day. A later edit cannot be saved with a past effective date. The test is `test_mid_month_edit_rescores_the_whole_month`.

The 7 day cleanup command is `python -m scripts.cleanup_receipt_pictures` (BR-RCP-01). Nothing schedules it. Owner: Mick. Target: not set.
