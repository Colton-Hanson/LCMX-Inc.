# Requirements Specification: Shared Expense Management Tool

*CS451R Agile Software Engineering Capstone, Fall 2026 · Required document 2 · Use-case-based template*

| Document field | Team entry |
|---|---|
| Project name | Shared Expense Management Tool |
| Team name and members | LCMX Inc.: Colton "Cole" Hanson, Mick Leinbach, Lukas Viskovic, Xander McKie |
| Sponsor and instructor | Commerce Bank mentors and Prof. Syed Jawad Hussain Shah |
| Version and status | 2.3 Approved baseline |
| Date | December 7, 2026 |
| Requirements lead | Xander McKie |
| Implementation baseline | `main` at commit `34f4cea` (Dec 6, 2026). It adds three web-client accessibility fixes to `c4bbcd2`, the commit the team reviewed. |

This document is the behavioral source for the product. Use cases are the primary way functional requirements are gathered. FR statements cover behavior that spans use cases or needs more precision than a flow step. NFR statements give a measurable target and a verification method. Every Must use case and requirement traces to a Jira story, a sprint, an architecture component, and a test case in [testspec.md](testspec.md). How the code is arranged is in [systemarchitecture.md](systemarchitecture.md).

## Revision history

| Version | Date | Author | Change and approval |
|---|---|---|---|
| 1.0 | Sep 16, 2026 | Cole, Mick, Xander, Lukas | Sixteen use cases (old IDs UC-01 to UC-16) and informal requirement notes. Charter baseline Sep 21. |
| 1.1 | Nov 19, 2026 | Xander McKie | Nov 19 decisions written onto the existing use cases. |
| 1.2 | Nov 24, 2026 | Xander McKie | Status note for what was in the repository. Graded version. |
| 1.3 | Dec 2, 2026 | Xander McKie | First pass at template sections. Create Account and Login separated. |
| 2.0 | Dec 6, 2026 | Xander McKie | Rebuilt on the course template in response to instructor feedback. Every use case, FR, NFR, business rule, data item, interface, question and change has a stable ID. Detailed forms for every Must use case. Testable FR and NFR statements with measured targets. Business rules, data, LLM interface contract, traceability, sprint mapping and change control added. All open questions closed or given an owner and a target. Statuses synchronized with commit `c4bbcd2`. Reviewed and approved Dec 6 by Cole Hanson, Mick Leinbach and Lukas Viskovic (section 9.3). |
| 2.1 | Dec 7, 2026 | Xander McKie | Merged `main` at `34f4cea`. Dec 7 results recorded for NFR-PER-01, NFR-PER-02, NFR-A11Y-03, NFR-A11Y-04 and NFR-USE-01. NFR-PER-01 now names 4 devices on the demo laptop (CHG-015). Approved by Xander as requirements lead. |
| 2.2 | Dec 7, 2026 | Xander McKie | CHG-016: the demo laptop serves HTTPS with a local certificate and `COOKIE_SECURE=true`; NFR-SEC-01 measured. CHG-017: the live demo uses the Qwen reader; Haiku stays the fallback. Q-005, Q-013, D-003 and INT-004 updated. Approved by Xander as requirements lead. |
| 2.3 | Dec 7, 2026 | Xander McKie | CHG-018: final presentation Dec 11 on Zoom with a recorded demo; Dec 7 is documents and code. Q-009 closed (Mick ran the cleanup). NFR-CMP-01 and NFR-A11Y-02 measured on every screen. Approved by Xander as requirements lead. |

## Contents

1. [Introduction](#1-introduction)
2. [Stakeholders, actors and goals](#2-stakeholders-actors-and-goals)
3. [Product context and constraints](#3-product-context-and-constraints)
4. [Use case model](#4-use-case-model)
5. [Functional requirements and detailed use cases](#5-functional-requirements-and-detailed-use-cases)
6. [Nonfunctional requirements](#6-nonfunctional-requirements)
7. [Data and external interfaces](#7-data-and-external-interfaces)
8. [Traceability and sprint mapping](#8-traceability-and-sprint-mapping)
9. [Review and change control](#9-review-and-change-control)
10. [Appendix A: Reusable detailed use case form](#appendix-a-reusable-detailed-use-case-form)
11. [Appendix B: Former identifiers](#appendix-b-former-identifiers)

---

# 1 Introduction

## 1.1 Purpose and audience

This specification states what the Shared Expense Management Tool must do and how well it must do it, in statements a test can pass or fail. It is written for four readers:

| Reader | How they use this document |
|---|---|
| Team developers (Cole, Mick, Lukas) | Build each story against a use case flow and the FR and BR IDs it lists. |
| Tester and document owner (Xander) | Derive and maintain the test cases in [testspec.md](testspec.md) from the acceptance-test IDs. |
| Instructor (Prof. Jawad) | Grade scope, completeness and traceability. |
| Sponsor (Commerce Bank mentors) | Confirm the scope boundary (no bank access, no real money) and the admin privacy rule. |

It supports design (architecture components are named in section 8), sprint planning (section 8.2 maps stories to sprints), testing (every Must item names a TC ID) and the sponsor review (sections 1.3 and 3).

## 1.2 Problem and product vision

**Problem.** People who share a home, a trip or a relationship already share money, but not a reliable record of it. Receipts get lost, one person quietly covers more than their share, and the correction happens weeks later in a text message. Budgeting apps model one person. Bill-splitting apps split a bill but give no line-item detail, budgets or analysis.

**Vision.** A shared ledger for people who already trust each other: capture an expense in seconds, by hand or from a receipt photo, split it fairly to the cent, and always know who owes whom. The app observes and reports. It never touches a bank and never moves money.

## 1.3 Scope

| In scope (release 1.0, Dec 7, 2026) | Out of scope |
|---|---|
| Accounts: register, log in, persistent sessions, log out, profile and settings, profile photo, email change with verification, password change | Real banking connections, real money movement, payments, transfers and real card data |
| Guest handling: every internal page sends a guest to login | A content management system (WordPress or similar) |
| Groups by type, invitations, member removal with a balance check, events as member subsets | A native mobile app (the web app is responsive instead) |
| Manual expenses with category, event and payer; even, custom and percentage splits; autosplit with a saved group default; edit and delete | Blocking or enforcing budget rules |
| Receipt upload (JPEG or PDF, file, gallery or camera), AI reading into structured data, mandatory human review and item assignment, picture deletion with data kept | Any site-admin access to an individual customer's data |
| Recurring monthly bills | Comments and emoji reactions on expenses (FR-SOC-03, cut, CHG-012) |
| Pairwise balances, full or partial settlement recorded as a payment made outside the app | Rule-based or AI spending advice (FR-ANL-06, cut, CHG-012) |
| Group, per-person and personal budget goals that report and never block | Password reset by email (FR-ACC-11, deferred stretch goal, Q-011) |
| Monthly analysis with category totals, member and store metrics, and an empty state | Account deletion (Q-003, deferred, CHG-013); making another member a group admin (Q-018) |
| Activity history and in-app notifications | Email delivery of invitations and notifications (in-app only) |
| Separate site-admin login with a counts-only dashboard, access log, and grant or revoke of other admins | Hosted public deployment (the demo runs on one team laptop, CHG-014, CHG-016) |

## 1.4 Definitions and conventions

| Term | Definition |
|---|---|
| Actor | A person, role or external system outside the product boundary that interacts with the product. |
| Use case | A goal-oriented interaction between an actor and the system. IDs are `UC-AREA-##`. |
| Scenario | One path through a use case: the main success scenario or a numbered alternate or exception flow (for example `3a`). |
| Functional requirement (FR) | A capability, rule, validation, calculation or system response the product must provide. IDs are `FR-AREA-##`. |
| Nonfunctional requirement (NFR) | A measurable quality or constraint, with a target, operating conditions and a verification method. IDs are `NFR-AREA-##`. |
| Business rule (BR) | A policy that holds regardless of screen design. IDs are `BR-AREA-##`. |
| Must / Should / Could | Must is mandatory for release. Should is wanted and may be deferred with a recorded reason. Could is cut first. |
| Customer | A registered user (Commerce Bank customer persona). |
| Group admin | A customer flagged admin on one group. The group's creator starts as its admin. |
| Site admin | A Commerce Bank staff account in the separate `admin_users` table. Sees counts only. |
| Accepted member | A customer whose invitation to a group has status `accepted`. Pending and declined invitees are not members. |
| Event | A named subset of a group's accepted members. An expense may be tagged with one event. |
| Split | One participant's share of an expense, in whole cents. |
| Balance | The net debt between two members inside one group after opposite debts cancel. |
| Settlement | A record that one member paid another outside the app. It reduces a balance and moves no money. |
| Reader | The process that turns a receipt picture into structured data. The demo reader is Qwen3.5-2B Q4_K_M with RapidOCR on the laptop (Q-005, CHG-017). The Haiku 5.5 reader in `temporary-reader/` is the fallback. |
| Receipt status | `uploaded`, `reading`, `read`, `failed`, `confirmed` or `abandoned`. |
| TC ID | A test case in [testspec.md](testspec.md). |
| Story | A Jira issue in the SCRUM project, written `SCRUM-##`. |

All money is US dollars stored as exact decimals (`NUMERIC`), never floating point. All data in development, tests, screenshots and demos is fabricated.

## 1.5 Assumptions, dependencies and open questions

Every open question has an owner and a target. Questions closed on or before Dec 6 keep their row so the decision is traceable. Former open-issue numbers (OI-xx) are shown in brackets.

| ID | Type | Statement | Owner | Target resolution | Status |
|---|---|---|---|---|---|
| A-001 | Assumption | All four team members remain available through Dec 7. | Xander | Dec 7 | Holds |
| A-002 | Assumption | Demo and test data are synthetic. The four seed accounts and the seven `seed_monthly_report.py` accounts are fabricated. | Mick | Each demo | Holds |
| A-003 | Assumption | Customers use a current desktop or mobile browser (NFR-CMP-03). | Cole | Dec 7 | Holds |
| A-004 | Assumption | The demo laptop has Docker, Python 3.12 and Node 22, as the README requires. | Xander | Dec 7 | Holds |
| D-001 | Dependency | Anthropic Messages API and an API key for the fallback reader (INT-002). | Cole | Dec 7 | Met. Key is in `temporary-reader/.env`, not in git. |
| D-002 | Dependency | PostgreSQL 16 (Docker `postgres:16` locally). | Mick | Sep 25 | Met |
| D-003 | Dependency | Local Qwen vision model and an adapter with the same output contract as INT-002. | Cole | Dec 7, before the demo video | Runs on the demo laptop; adapter commit due Dec 7 (CHG-017). |
| Q-001 | Open question | [OI-13] Which aggregates count as site-level data? | Lukas | Dec 6 | Closed. Four counts only: uptime, denied attempts, total users, flagged issues (BR-ADM-01). Any new figure needs a change request. |
| Q-002 | Open question | [OI-15] One admin role or several (read-only staff versus someone who can revoke)? | Lukas | Dec 6 | Closed. One role. Any active site admin can grant or revoke another; the last active admin cannot be revoked (BR-ADM-02). Built and tested (TC-ADM-04). |
| Q-003 | Open question | [OI-22] Can a customer delete their account, and what happens to shared expenses? | Lukas | After Dec 7 delivery | Deferred (CHG-013). Not in release 1.0. Shared expenses would have to stay for the other members. |
| Q-004 | Open question | [OI-30] Maximum receipt file size. | Mick | Dec 6 | Closed. 10 MB (`MAX_RECEIPT_MB`), images at most 25 megapixels (FR-EXP-16). |
| Q-005 | Open question | [OI-31, OI-03] Production receipt reader. | Cole | Decision Dec 6; adapter commit Dec 7 | Decided (CHG-008, CHG-017). Reader: local Qwen with RapidOCR, used in the live demo. Fallback: Claude Haiku 5.5 through `temporary-reader/`, the only reader in the repo at `34f4cea`. Cole reported 95.7% on his last tuned Qwen run and about 47% untuned (NFR-PER-02). |
| Q-006 | Open question | [OI-32] Load target and usability success rate. | Xander | Dec 6 | Closed (CHG-009). NFR-PER-01 and NFR-USE-01. |
| Q-007 | Open question | [OI-12] Does a mid-month goal edit apply to spending already saved? | Lukas | Dec 6 | Closed. Whole-month rescoring (BR-BUD-02). |
| Q-008 | Open question | [OI-09] What happens when a goal is passed: flag, notification, or both? | Lukas | Dec 6 | Closed. A visual "over" flag on the Budgets page. No notification. The expense always saves (BR-BUD-01). |
| Q-009 | Open question | How is the 7-day receipt picture cleanup scheduled on the demo laptop? | Mick | Dec 7 | Closed Dec 7. No scheduler; Mick ran `python -m scripts.cleanup_receipt_pictures` by hand before the demo video (team-reported). Run it by hand again before any later demo. |
| Q-010 | Open question | Should the reader have an explicit request timeout and recover receipts stuck in `reading`? | Cole | After Dec 7 delivery | Open. Today the SDK default timeout (600 s) applies and a stuck receipt needs a manual reset (INT-002). |
| Q-011 | Open question | [OI-02] Password reset. | Lukas | After Dec 7 delivery | Deferred stretch goal. FR-ACC-11 not built. |
| Q-012 | Open question | [OI-26] The Charter names unittest; the code uses pytest and Vitest. | Xander | Oct 29 | Closed. Exception accepted (CHG-010, architecture ADR-04). |
| Q-013 | Open question | Is HTTPS required for the final demo? | Xander | Dec 7 | Closed (CHG-014, CHG-016). The demo laptop serves HTTPS with a local certificate so other devices on the room network can use it, with `COOKIE_SECURE=true` (NFR-SEC-01). |
| Q-014 | Open question | [OI-06] Who can add and remove members? | Xander | Oct 12 | Closed (SCRUM-61). Any accepted member invites. Only a group admin removes (BR-GRP-01). |
| Q-015 | Open question | [OI-16, OI-17] When is a receipt picture deleted? | Mick | Oct 26 and Nov 19 | Closed. Kept after confirmation until the user deletes it. Unconfirmed pictures are deleted after 7 days (BR-RCP-01, BR-RCP-02). |
| Q-016 | Open question | [OI-18] Who records a settlement, and must the other person confirm? | Lukas | Nov 19 | Closed. Either party or a group admin. No confirmation (BR-SET-01). |
| Q-017 | Open question | Who may edit or delete an expense? | Lukas | Dec 6 | Closed (CHG-005). Creator or group admin edits. Only a group admin deletes (BR-EXP-01). |
| Q-018 | Open question | How does a group admin make another member an admin? The Make admin button is disabled and no route exists, so a sole admin cannot leave a group. | Lukas | After Dec 7 delivery | Open. Deferred. |

---

# 2 Stakeholders, actors and goals

## 2.1 Stakeholders

| Stakeholder | Interest or decision | How requirements are validated |
|---|---|---|
| Commerce Bank mentors | Sponsor alignment, scope boundary, admin privacy, technical feedback | Oct 30 prototype demo feedback (token cost, Venmo, edit split balances), final presentation on Zoom Dec 11 with a recorded demo (CHG-018) |
| Prof. Syed Jawad Hussain Shah | Course expectations, documents and grading | Document submissions, graded feedback (Dec 2026), final demo |
| Customers (people who share costs) | Correct balances, privacy of their own data, quick capture | Use case walkthroughs, Selenium walkthrough, usability test (NFR-USE-01) |
| Commerce Bank staff (site admins) | Watch service health without seeing customer data | TC-ADM-01 to TC-ADM-04 |
| Team LCMX Inc. | Build, test and document the product | Sprint reviews, code review, automated suites |

## 2.2 Actors and user characteristics

| Actor ID | Actor or role | Goals | Knowledge, permissions and needs |
|---|---|---|---|
| ACT-01 | Guest (prospective user) | Learn what the site is, create an account or log in | Untrusted. Reaches only `/login` and `/register`. |
| ACT-02 | Customer (registered user) | Record and split shared costs, see balances, settle up, budget, review spending | Ordinary web skills, phone or PC. Sees only groups where they are an accepted member and only their own activity. Needs labelled forms, keyboard support and phone layout. |
| ACT-03 | Group admin | Everything ACT-02 does, plus remove members, set group goals and the group default split, and delete expenses | A customer with `is_admin` on that group. Rights end at the group boundary. |
| ACT-04 | Site admin (Commerce Bank staff) | Check service health; grant or revoke other site admins | Logs in on `/admin/login` against `admin_users`. Counts only. Refused on every customer route. |
| ACT-05 | Receipt reader (external system) | Turn a receipt picture into structured items | Untrusted output. Everything it returns is validated and reviewed by a person before it touches a balance. |
| ACT-06 | Host scheduler or operator (supporting) | Run the daily cleanup and recurring-bill jobs | A person or cron on the demo laptop. Uses the backend's own environment. |

## 2.3 Actor goal summary

| Actor | Goal | Success outcome | Use case |
|---|---|---|---|
| Guest | Create an account | Account stored with a hashed password; Home opens | UC-ACC-01 |
| Customer | Log in and stay logged in | Session cookie set; protected pages open | UC-ACC-02 |
| Customer | Keep profile and settings current | Name, photo, email, password and notification preferences saved | UC-ACC-03 |
| Guest | Reach a protected page | Sent to login with no hint the page exists | UC-GST-01 |
| Customer | Start a group with the right people | Group saved; invitees see a pending invite | UC-GRP-01 |
| Group admin | Remove someone from a group | Member removed, with a warning if they still owe | UC-GRP-02 |
| Customer | Track a trip for only some members | Event saved with a member subset | UC-GRP-03 |
| Customer | Record a cost and split it | Expense, splits and balances saved together | UC-EXP-01 |
| Customer | Turn a read receipt into a fair expense | Items corrected, assigned, and saved as one expense | UC-EXP-02 |
| Customer | Remove a receipt picture | Picture deleted; items and expense kept | UC-EXP-03 |
| Customer | Avoid typing a receipt | Receipt uploaded and read into items | UC-EXP-04 |
| Customer or group admin | Fix or remove a mistake | Expense edited or deleted; balances recomputed | UC-EXP-05 |
| Customer | Stop re-entering rent | A monthly bill repeats once per month | UC-EXP-06 |
| Customer | Split without math | Total divided evenly or by the saved group default | UC-EXP-07 |
| Customer | Clear a debt | Payment made outside the app recorded; balance reduced | UC-SET-01 |
| Customer or group admin | Plan spending | Goals saved and tracked; overruns flagged | UC-BUD-01 |
| Customer | See where money went | Monthly totals, member and store metrics, or an empty state | UC-ANL-01 |
| Customer | See what happened | Private list of their expenses and settlements | UC-SOC-01 |
| Customer | Hear about changes that involve them | In-app notice with an unread badge | UC-SOC-02 |
| Site admin | Check site health | Four counts and the refused-access log | UC-ADM-01 |
| Site admin | Bring on or remove staff | Admin account granted or revoked | UC-ADM-02 |

---

# 3 Product context and constraints

## 3.1 Product environment and system boundary

The product is a three-tier web application. A React single-page app (Vite, Bootstrap 5) runs in the browser and calls a FastAPI REST service as JSON. FastAPI uses SQLAlchemy to read and write PostgreSQL 16. Sessions are random tokens in an HttpOnly cookie; only the token's hash is stored. A separate reader process (`temporary-reader/`) watches for uploaded receipts and calls the reader model (INT-002). For release 1.0 the whole stack runs on one team laptop: Docker Postgres, Uvicorn on port 8000, and the Vite server on port 5173, which proxies `/api` to the backend. Design detail is in [systemarchitecture.md](systemarchitecture.md) sections 5 to 9.

Inside the boundary: the web client, the API, the database, the reader process and the two maintenance scripts. Outside the boundary: the browser, the reader model service, the host scheduler, and any bank (never connected).

## 3.2 Sponsor brief baseline

| Brief item | How this product meets it | Evidence |
|---|---|---|
| Full-stack web application chosen by the team; no CMS | React + FastAPI + PostgreSQL | Repository |
| Meaningful financial component | Shared ledger, splits, balances, settlements, budgets, analysis | UC-EXP-01, UC-SET-01, UC-BUD-01, UC-ANL-01 |
| Registration and login with secure password hashes | Argon2 via `pwdlib`; plain text never stored | FR-ACC-05, NFR-SEC-02, TC-ACC-12 |
| A database, a front-end framework, exactly one CSS framework | PostgreSQL, React, Bootstrap 5 only | NFR-MNT-02 |
| Login/Register, Home/Dashboard, Profile/Settings, at least two more pages | Login, Register, Home, Settings, plus Groups, Group, Add Expense, Balances, Receipts, Budgets, Monthly Report, Activity, Admin | FR-PAGE-01 |
| Only fake or dummy financial data | Synthetic seed scripts; no card fields exist | BR-DATA-01, NFR-PRIV-01 |
| Unit testing; automated tests encouraged | pytest (backend, reader) and Vitest (frontend); Selenium walkthrough | NFR-QUA-01 |
| At least two stretch goals | Section 3.3 | |

## 3.3 Chosen stretch goals

| Stretch goal | Reason for selection | Use cases or requirements affected | Evidence | Status |
|---|---|---|---|---|
| Web API for backend interactions | The API already exists; documenting it makes it usable by others | FR-API-01, INT-001 | Swagger UI at `/api/docs`, API section of [userguide.md](userguide.md) | Done |
| AI receipt reading with human review | Removes the most tedious step and is the product's headline | UC-EXP-04, UC-EXP-02, NFR-PER-02 | `temporary-reader/` (40 tests), review screen | Done. The demo uses the Qwen reader (95.7% on Cole's tuned run); Haiku is the fallback. |
| Formal ADA audit beyond the internal checklist | Accessibility is a stated objective (Charter Obj-8) | NFR-A11Y-02 to NFR-A11Y-04 | axe-core scan (TC-A11Y-01) | Keyboard and screen-reader pass and an axe scan of every screen done Dec 7. |
| Self-hosted password reset | Charter stretch goal | FR-ACC-11 | none | Deferred (Q-011) |

## 3.4 Business rules

| Rule ID | Rule | Source | Related use cases |
|---|---|---|---|
| BR-DATA-01 | Development, testing and demonstrations use fabricated financial data only. No real bank, card or account numbers are collected or stored. | Sponsor brief | All |
| BR-SPL-01 | Money is whole cents. When a total does not divide evenly, the leftover cents go to named participants, one cent each, and the screen shows who got them. Shares always add up exactly to the total. | Charter, Nov 19 decision | UC-EXP-01, UC-EXP-07 |
| BR-SPL-02 | On a receipt, each item's shares add up to that item's line total to the cent ($10.00 across three people is 3.34, 3.33, 3.33). People not assigned to an item pay nothing for it. | Nov 19 decision | UC-EXP-02 |
| BR-SPL-03 | Custom amounts must add up exactly to the total, and percentages exactly to 100, or the expense is not saved. | Use case UC-03 (v1.0) | UC-EXP-01 |
| BR-GRP-01 | Any accepted member can invite. Only a group admin removes a member. A sole admin cannot remove themself. Removing someone who still owes or is owed needs explicit confirmation. | OI-06 (SCRUM-61) | UC-GRP-01, UC-GRP-02 |
| BR-GRP-02 | Only accepted members can see a group, its expenses, balances, receipts, budgets and analysis. Pending and declined invitees cannot. | Charter privacy objective | All group use cases |
| BR-EXP-01 | The person who created an expense, or a group admin, may edit it. Only a group admin may delete it. Editing or deleting recomputes balances in the same transaction. | Dec 6 decision (CHG-005) | UC-EXP-05 |
| BR-SET-01 | A settlement records a payment made outside the app. Either person on the debt, or a group admin, can record it. The other person does not confirm. It cannot exceed the outstanding debt. It cannot be undone in the app. | Nov 19 decision | UC-SET-01 |
| BR-RCP-01 | A receipt picture nobody confirms is deleted 7 days after upload by the cleanup job, the receipt is marked `abandoned`, and any extracted data is kept. | Nov 19 decision | UC-EXP-04 |
| BR-RCP-02 | A confirmed receipt keeps its picture until a user deletes it. Deleting the picture keeps the items and the expense. | Oct 26 and Nov 19 decisions | UC-EXP-03 |
| BR-RCP-03 | Nothing a reader returns changes a balance until a person reviews and confirms it. | Charter Obj-3 | UC-EXP-02, UC-EXP-04 |
| BR-BUD-01 | Budgets report and never block. An expense over a goal always saves and the goal shows as over. | Charter scope | UC-BUD-01 |
| BR-BUD-02 | A goal edit mid-month rescores the whole month: the limit active on the viewed day applies to spending from the first of the month through that day. Edits cannot use a past effective date. Revisions are append-only. | Dec 6 decision (Q-007) | UC-BUD-01 |
| BR-BUD-03 | Only a group admin sets group goals. Every accepted member can view them. Personal goals belong to their owner only. | Sprint 8 budget policy | UC-BUD-01 |
| BR-ADM-01 | Site admin data is four counts: uptime, denied-attempt count, total users, flagged issues. Names, emails, groups, expenses and receipts are never site-admin data. | Charter Obj-9, Q-001 | UC-ADM-01 |
| BR-ADM-02 | Any active site admin can grant or revoke another site admin. The last active site admin cannot be revoked. Revoking ends that admin's sessions. | Charter stakeholders, Q-002 | UC-ADM-02 |
| BR-ADM-03 | Every refused crossing (site admin to customer route, customer to admin route) is logged with actor, method, path and time, without customer identifiers. | Charter Obj-9 | UC-ADM-01 |
| BR-REC-01 | A recurring bill is added at most once per due month. A due day of 29 to 31 moves to the last day of shorter months. | Sprint 8 recurrence rules | UC-EXP-06 |

---

# 4 Use case model

## 4.1 Use case diagram

*Use case diagrams, release 1.0, Dec 6, 2026. Actors sit outside the system boundary; goal-oriented use cases sit inside. Dashed arrows are the include, extend and sequence relationships explained in 4.3. A group admin is a customer with extra rights on one group, so it inherits every customer use case.*

**Diagram A: customers and the systems that support them**

```mermaid
flowchart LR
    C(["ACT-02 Customer"])
    GA(["ACT-03 Group admin"])
    GA -. "is a" .-> C

    subgraph SYS["Shared Expense Management Tool"]
      direction TB
      ACC03(["UC-ACC-03 Manage profile"])
      GRP01(["UC-GRP-01 Create group and invite"])
      GRP03(["UC-GRP-03 Create an event"])
      EXP01(["UC-EXP-01 Add expense and split"])
      EXP07(["UC-EXP-07 Autosplit"])
      EXP06(["UC-EXP-06 Recurring bill"])
      EXP05(["UC-EXP-05 Edit or delete expense"])
      EXP04(["UC-EXP-04 Upload and read receipt"])
      EXP02(["UC-EXP-02 Review and assign items"])
      EXP03(["UC-EXP-03 Delete receipt picture"])
      SET01(["UC-SET-01 Settle up"])
      BUD01(["UC-BUD-01 Set budget goals"])
      ANL01(["UC-ANL-01 Monthly analysis"])
      SOC01(["UC-SOC-01 See activity"])
      SOC02(["UC-SOC-02 Notifications"])
      GRP02(["UC-GRP-02 Remove a member"])
    end

    RD(["ACT-05 Receipt reader"])
    OP(["ACT-06 Scheduler / operator"])

    C --- ACC03 & GRP01 & GRP03 & EXP01 & EXP05 & EXP04 & EXP02 & EXP03 & SET01 & BUD01 & ANL01 & SOC01 & SOC02
    GA --- GRP02
    EXP01 -. "include" .-> EXP07
    EXP06 -. "extend" .-> EXP01
    EXP04 -. "followed by" .-> EXP02
    EXP04 --- RD
    EXP06 --- OP
    EXP03 --- OP
```

**Diagram B: access and site administration**

```mermaid
flowchart LR
    G(["ACT-01 Guest"])
    SA(["ACT-04 Site admin"])
    subgraph SYS2["Shared Expense Management Tool"]
      direction TB
      ACC01(["UC-ACC-01 Create account"])
      ACC02(["UC-ACC-02 Log in"])
      GST01(["UC-GST-01 Guest sent to login"])
      ADM01(["UC-ADM-01 Admin login and dashboard"])
      ADM02(["UC-ADM-02 Grant or revoke admin"])
    end
    G --- ACC01 & ACC02 & GST01
    SA --- ADM01 & ADM02
```

## 4.2 Use case catalog

Status is the review status of the use case. Build shows the implementation at commit `c4bbcd2`. Target is the iteration (sprint) that delivered or will deliver it. Former IDs are mapped in Appendix B.

| ID | Use case name | Primary actor | Priority | Status | Build | Target | Owner |
|---|---|---|---|---|---|---|---|
| UC-ACC-01 | Create an account | ACT-01 Guest | Must | Approved | Implemented | It1 | Lukas |
| UC-ACC-02 | Log in and stay logged in | ACT-02 Customer | Must | Approved | Implemented | It1, It2 | Lukas |
| UC-ACC-03 | Manage profile and settings | ACT-02 Customer | Must | Approved | Implemented | It2, Dec 6 photo | Lukas |
| UC-GST-01 | Guest is sent to login | ACT-01 Guest | Must | Approved | Implemented | It2 | Cole |
| UC-GRP-01 | Create a group and invite members | ACT-02 Customer | Must | Approved | Implemented | It3 | Lukas |
| UC-GRP-02 | Remove a group member | ACT-03 Group admin | Must | Approved | Implemented | It3 | Lukas |
| UC-GRP-03 | Create an event | ACT-02 Customer | Must | Approved | Implemented | It3, It7 tag | Lukas |
| UC-EXP-01 | Add an expense manually and split it | ACT-02 Customer | Must | Approved | Implemented | It4 | Lukas |
| UC-EXP-02 | Review and assign a read receipt | ACT-02 Customer | Must | Approved | Implemented | It7 | Cole |
| UC-EXP-03 | Delete a receipt picture | ACT-02 Customer | Should | Approved | Implemented | It7, It10 cleanup | Lukas |
| UC-EXP-04 | Upload a receipt and have it read | ACT-02 Customer | Must | Approved | Implemented with the fallback reader | It6, It7 | Cole |
| UC-EXP-05 | Edit or delete an expense | ACT-02 / ACT-03 | Must | Approved | Implemented | It7, Dec 6 rule | Lukas |
| UC-EXP-06 | Set up a recurring monthly bill | ACT-02 Customer | Should | Approved | Implemented | It8 | Mick |
| UC-EXP-07 | Autosplit with the group default | ACT-02 Customer | Must | Approved | Implemented | It4, It6 | Lukas |
| UC-SET-01 | Settle up | ACT-02 Customer | Must | Approved | Implemented | It7 | Lukas |
| UC-BUD-01 | Set budget goals and track them | ACT-02 / ACT-03 | Must | Approved | Implemented | It8 | Lukas |
| UC-ANL-01 | View monthly analysis | ACT-02 Customer | Must | Approved | Implemented | It8 | Mick |
| UC-SOC-01 | See activity history | ACT-02 Customer | Must | Approved | Implemented | It9 | Cole |
| UC-SOC-02 | Receive in-app notifications | ACT-02 Customer | Should | Approved | Implemented | It8, It9 | Cole |
| UC-ADM-01 | Site admin login and dashboard | ACT-04 Site admin | Must | Approved | Implemented | It9 | Cole |
| UC-ADM-02 | Grant or revoke site admin access | ACT-04 Site admin | Should | Approved | Implemented (API) | It10 | Lukas |

## 4.3 Use case relationships and scope notes

| Relationship or boundary | Explanation and reason |
|---|---|
| UC-EXP-01 includes UC-EXP-07 | Every manual expense uses the split engine. Autosplit is the default split step, so it is written once. |
| UC-EXP-04 is followed by UC-EXP-02 | A read receipt does nothing until a person reviews it (BR-RCP-03). They are separate use cases because they happen at different times and can fail separately. |
| UC-EXP-06 extends UC-EXP-01 | Marking an expense "repeats monthly" adds a scheduled copy; without it UC-EXP-01 runs unchanged. |
| Old UC-03 "Create split payment" | Merged into UC-EXP-01 (split at expense creation) and UC-EXP-06 (repeat schedule). A split never exists without an expense, so a separate flow added nothing (CHG-003). |
| Old UC-01 "Create Account / Login" | Split into UC-ACC-01 and UC-ACC-02 because the goals and flows differ (CHG-001). |
| Out-of-scope goal: pay a friend through Venmo | Raised by the sponsor on Oct 30. Out of scope: the product never moves money (BR-SET-01). |
| Out-of-scope goal: comment or react on an expense | Could priority, cut at the Dec 2 feature freeze (CHG-012). |
| Out-of-scope goal: get spending advice | Could priority, cut (CHG-012). |
| Out-of-scope goal: delete my account | Deferred (Q-003, CHG-013). |

---

# 5 Functional requirements and detailed use cases

Each Must use case has the full form. Should use cases use the same form. Steps are numbered; alternate and exception flows are numbered by the step they branch from. "Accepted member" and "group admin" are defined in section 1.4.

## 5.1 UC-ACC-01 Create an account

| Field | Team entry |
|---|---|
| Use case ID and name | UC-ACC-01 Create an account |
| Goal | A new person gets an account and lands on Home without a second login. |
| Primary actor | ACT-01 Guest |
| Supporting actors | None |
| Trigger | The guest chooses Create an account on the login page. |
| Preconditions | No valid session. The guest is on `/register`. |
| Success postconditions | One `users` row exists with the email trimmed and lowercase and an Argon2 password hash. The browser then logs the new customer in (UC-ACC-02), so a session row and an HttpOnly cookie exist and Home is shown. |
| Minimum guarantee | A failed attempt saves no user row and starts no session. The response never echoes the submitted password. |
| Priority, status, target, owner | Must; Approved; It1; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Guest | Enters an email address. |
| 2 | System | Checks the email format as the guest types and shows the password rules under the password field. |
| 3 | Guest | Enters a password and enters it again. |
| 4 | System | Shows each rule as met or unmet and confirms the two entries match. |
| 5 | Guest | Presses Create account. |
| 6 | System | Validates the request on the server (FR-ACC-02, FR-ACC-03), hashes the password and saves the user (201). The browser immediately logs in with the same credentials and opens Home. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Email format is invalid | Inline error under the field. Create account stays disabled. Return to step 1. |
| 4a | 4 | Password misses a rule (fewer than 8 characters, no capital, or no symbol) | The unmet rule is marked. Submission blocked in the browser. If sent anyway, the server answers 422 and saves nothing. Return to step 3. |
| 4b | 4 | The two entries differ | "Passwords do not match." Submission blocked. Return to step 3. |
| 6a | 6 | Email already registered | 409. The guest is told an account may exist and is pointed to log in. No second account. |
| 6b | 6 | Too many registrations from one address (more than 10 a minute) | 429 with `Retry-After`. Nothing saved. The guest retries later. |
| 6c | 6 | Database unavailable | Generic error, no stack trace. Nothing saved. The guest retries. |
| 6d | 6 | Account saved but the automatic login fails | The guest is sent to the login page with "Your account was created. Log in to continue." |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-DATA-01 |
| Data inputs and outputs | DATA-USER (email, name, password hash), DATA-SESSION. Test values: `ann@example.com` / `Aaaaaaa!` |
| Functional requirements | FR-ACC-01, FR-ACC-02, FR-ACC-03, FR-ACC-04, FR-ACC-05, FR-ACC-06 |
| Nonfunctional requirements | NFR-SEC-02, NFR-SEC-03, NFR-SEC-05, NFR-A11Y-01 |
| Acceptance and test evidence | TC-ACC-01, TC-ACC-02, TC-ACC-03, TC-ACC-04, TC-ACC-05, TC-ACC-06, TC-ACC-12, TC-SEC-03 |
| Open questions and assumptions | A-002 |
| Backlog mapping | SCRUM-11 (form), SCRUM-13 (endpoint), SCRUM-16 (users table) |

## 5.2 UC-ACC-02 Log in and stay logged in

| Field | Team entry |
|---|---|
| Use case ID and name | UC-ACC-02 Log in and stay logged in |
| Goal | A returning customer reaches their own Home and stays signed in after closing the browser. |
| Primary actor | ACT-02 Customer |
| Supporting actors | None |
| Trigger | The customer submits the login form. |
| Preconditions | An account exists. No valid session. |
| Success postconditions | A session row with an expiry (default 168 hours, `SESSION_EXPIRE_HOURS`) and an HttpOnly, SameSite=Lax cookie exist. Home is shown. The session survives a browser restart until expiry or logout. |
| Minimum guarantee | A failed login starts no session and reveals neither whether the email exists nor which field was wrong. |
| Priority, status, target, owner | Must; Approved; It1 and It2; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Enters email and password and presses Log in. |
| 2 | System | Finds the account by lowercase email and verifies the hash. |
| 3 | System | Creates a session, sets the cookie and opens Home. |
| 4 | Customer | Later presses Log out. |
| 5 | System | Revokes the session and clears the cookie. Protected pages now send them to login. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Unknown email or wrong password | 401 with the same text in both cases: "Invalid email or password." Return to step 1. |
| 2b | 2 | More than 15 login attempts in a minute from one address | 429 with `Retry-After`. The customer waits. |
| 3a | 3 | Cookie later expired or revoked | The next protected request returns 401 and the browser goes to login (UC-GST-01). |
| 5a | 5 | Log out without a valid session | Answer is still success (idempotent); nothing changes. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-DATA-01 |
| Data inputs and outputs | DATA-USER, DATA-SESSION (token hash, expiry, revoked flag) |
| Functional requirements | FR-ACC-07, FR-ACC-08, FR-ACC-09, FR-ACC-10, FR-ACC-13 |
| Nonfunctional requirements | NFR-SEC-02, NFR-SEC-04, NFR-SEC-05 |
| Acceptance and test evidence | TC-ACC-06, TC-ACC-07, TC-ACC-08, TC-ACC-09, TC-SEC-03 |
| Open questions and assumptions | Q-011 (password reset deferred) |
| Backlog mapping | SCRUM-12, SCRUM-15, SCRUM-31, SCRUM-37 |

## 5.3 UC-ACC-03 Manage profile and settings

| Field | Team entry |
|---|---|
| Use case ID and name | UC-ACC-03 Manage profile and settings |
| Goal | A customer keeps their name, photo, email, password and notification preferences current. |
| Primary actor | ACT-02 Customer |
| Supporting actors | None (email delivery is demo-only) |
| Trigger | The customer opens Settings. |
| Preconditions | Logged in. |
| Success postconditions | The changed fields are saved. An email change takes effect only after its verification token is confirmed. A password change revokes all of the customer's sessions, so every device logs in again. |
| Minimum guarantee | Invalid input saves nothing and the previous values stay. |
| Priority, status, target, owner | Must (sponsor brief page); Approved; It2, photo Dec 6; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Opens Settings. |
| 2 | System | Shows name, photo, email, and the four notification preferences. |
| 3 | Customer | Changes the name or a preference and saves. |
| 4 | System | Validates and saves, then confirms. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 3a | 3 | Customer uploads a profile photo | JPEG, PNG or WebP up to 2 MB is cropped square, resized to 256 px and saved as JPEG. Only the owner can fetch it. A larger file gets 413 and another type 422; nothing changes. |
| 3b | 3 | Customer changes email | A verification token (30 minutes) is issued. The address changes only after `POST /profile/email-change/confirm`. An expired or wrong token changes nothing. |
| 3c | 3 | Customer changes password | Current password is required. The new one must meet FR-ACC-03. All of the customer's sessions are revoked and they log in again. |
| 4a | 4 | Validation fails | Inline error. Nothing saved. Return to step 3. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-DATA-01 |
| Data inputs and outputs | DATA-USER, DATA-PHOTO |
| Functional requirements | FR-ACC-14, FR-ACC-15, FR-ACC-16, FR-ACC-17, FR-ACC-18 |
| Nonfunctional requirements | NFR-SEC-03, NFR-SEC-07 |
| Acceptance and test evidence | TC-ACC-10, TC-ACC-13, TC-ACC-14, TC-ACC-15, TC-ACC-17 |
| Open questions and assumptions | Q-003 (account deletion deferred) |
| Backlog mapping | SCRUM-33, SCRUM-34, SCRUM-35, SCRUM-36, SCRUM-38, SCRUM-40 |

## 5.4 UC-GST-01 Guest is sent to login

| Field | Team entry |
|---|---|
| Use case ID and name | UC-GST-01 Guest is sent to login |
| Goal | A visitor without a valid session sees only login and register, and learns nothing about internal pages. |
| Primary actor | ACT-01 Guest |
| Supporting actors | None |
| Trigger | The visitor opens any URL, including an internal one from a bookmark. |
| Preconditions | No session, or an expired or revoked one. |
| Success postconditions | The visitor is on `/login`. No internal data was sent. |
| Minimum guarantee | No protected API route returns data without a valid session. |
| Priority, status, target, owner | Must; Approved; It2; Cole |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Guest | Opens the site or an internal URL. |
| 2 | System | The browser route guard checks the session with `GET /auth/me`. |
| 3 | System | No valid session: redirect to `/login` with no message that the page exists. |
| 4 | Guest | Logs in (UC-ACC-02) or registers (UC-ACC-01). |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Session expired or revoked | Treated as no session. Step 3. |
| 2b | 2 | A protected API route is called directly | 401 "Authentication required." No data. |
| 2c | 2 | A logged-in customer opens an `/admin` page | 403 and the Access denied page (UC-ADM-01 flow 5a). |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-GRP-02 |
| Data inputs and outputs | DATA-SESSION |
| Functional requirements | FR-ACC-12, FR-ACC-13 |
| Nonfunctional requirements | NFR-SEC-04 |
| Acceptance and test evidence | TC-ACC-11, TC-SEC-01, TC-SEC-06 |
| Open questions and assumptions | None |
| Backlog mapping | SCRUM-32, SCRUM-39 |

## 5.5 UC-GRP-01 Create a group and invite members

| Field | Team entry |
|---|---|
| Use case ID and name | UC-GRP-01 Create a group and invite members |
| Goal | A customer starts a shared ledger with the right people. |
| Primary actor | ACT-02 Customer |
| Supporting actors | Invited customers |
| Trigger | The customer chooses Create group. |
| Preconditions | Logged in. |
| Success postconditions | A group with a name and a type exists. The creator is an accepted member and its admin. Each invitee has a pending invitation shown on their Home. |
| Minimum guarantee | A cancelled or failed creation saves no group and no invitations. |
| Priority, status, target, owner | Must; Approved; It3; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Enters a group name (1 to 100 characters) and picks a type: roommate, partner, family or outing. |
| 2 | Customer | Adds invitees by email and presses Create. |
| 3 | System | Saves the group, makes the creator admin, and creates a pending invitation for each registered invitee. |
| 4 | Invitee | Sees the pending invitation on Home and accepts. |
| 5 | System | Marks the membership accepted. The group appears in the invitee's list on every device. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 1a | 1 | Type not in the list, or name empty | 422. Nothing saved. Return to step 1. |
| 2a | 2 | Customer cancels | Nothing saved. Return to Groups. |
| 3a | 3 | Invitee email has no account | 404 with a message to ask them to register first. No invitation row. |
| 3b | 3 | Invitee already invited or already a member | 409. No duplicate. |
| 3c | 3 | Inviter is not an accepted member of the group | 403. |
| 4a | 4 | Invitee declines | Status becomes declined. They are not a member and cannot see the group. |
| 4b | 4 | Someone other than the invitee answers the invitation | 404. Nothing changes. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-GRP-01, BR-GRP-02 |
| Data inputs and outputs | DATA-GROUP, DATA-MEMBER |
| Functional requirements | FR-GRP-01 to FR-GRP-08, FR-GRP-16 |
| Nonfunctional requirements | NFR-SEC-07, NFR-CMP-01 |
| Acceptance and test evidence | TC-GRP-01 to TC-GRP-08, TC-GRP-15 |
| Open questions and assumptions | Q-014 |
| Backlog mapping | SCRUM-62, SCRUM-64, SCRUM-65, SCRUM-68, SCRUM-71, SCRUM-72 |

## 5.6 UC-GRP-02 Remove a group member

| Field | Team entry |
|---|---|
| Use case ID and name | UC-GRP-02 Remove a group member |
| Goal | A group admin removes someone without silently losing what they owe or are owed. |
| Primary actor | ACT-03 Group admin |
| Supporting actors | The member being removed |
| Trigger | The admin chooses Remove next to a member in Group settings. |
| Preconditions | The actor is an accepted admin of the group. |
| Success postconditions | The membership is gone. Past expenses stay in the group's history. The removed member no longer sees the group. |
| Minimum guarantee | A member with a nonzero balance is never removed without explicit confirmation. |
| Priority, status, target, owner | Must; Approved; It3; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Group admin | Opens Group settings and sees each member with status. |
| 2 | Group admin | Chooses Remove on a member. |
| 3 | System | Checks the member's balance in this group. It is zero. |
| 4 | System | Removes the membership and refreshes the list. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 3a | 3 | Member owes or is owed money | 409 with the amount. The screen warns. The admin settles first or repeats with `confirm=true`, which removes them and keeps the balance history. |
| 2a | 2 | Actor is not a group admin | 403. Nothing changes. |
| 2b | 2 | The sole admin tries to remove themself | 409 "Cannot remove the group's sole administrator." Promoting another member is not in release 1.0 (Q-018). |
| 2c | 2 | Target is not a member | 404. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-GRP-01 |
| Data inputs and outputs | DATA-MEMBER, DATA-BALANCE |
| Functional requirements | FR-GRP-08 to FR-GRP-12 |
| Nonfunctional requirements | NFR-SEC-07 |
| Acceptance and test evidence | TC-GRP-08, TC-GRP-09, TC-GRP-10, TC-GRP-11 |
| Open questions and assumptions | Q-014 |
| Backlog mapping | SCRUM-66, SCRUM-69 |

## 5.7 UC-GRP-03 Create an event

| Field | Team entry |
|---|---|
| Use case ID and name | UC-GRP-03 Create an event |
| Goal | Track a trip or dinner for only the members who were there. |
| Primary actor | ACT-02 Customer |
| Supporting actors | None |
| Trigger | The customer chooses New event inside a group. |
| Preconditions | The customer is an accepted member of the group. |
| Success postconditions | An event with a name and at least one accepted member exists. Expenses in that group can be tagged with it. |
| Minimum guarantee | An invalid or cancelled event saves nothing. |
| Priority, status, target, owner | Must; Approved; It3 (tag It7); Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Enters an event name and picks All members or specific accepted members. |
| 2 | Customer | Presses Create event. |
| 3 | System | Saves the event and its members. |
| 4 | Customer | Later adds an expense and picks this event; the participant list starts from the event's members (UC-EXP-01). |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 1a | 1 | Zero members selected | Create disabled; the server answers 422 if sent. |
| 1b | 1 | A selected person is not an accepted member, or is listed twice | 422. Nothing saved. |
| 2a | 2 | Customer cancels | Nothing saved. |
| 2b | 2 | Actor is not a member of the group | 403. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-GRP-02 |
| Data inputs and outputs | DATA-EVENT, DATA-EXPENSE (`event_id`) |
| Functional requirements | FR-GRP-13, FR-GRP-14, FR-GRP-15 |
| Nonfunctional requirements | NFR-SEC-07 |
| Acceptance and test evidence | TC-GRP-12, TC-GRP-13, TC-GRP-14 |
| Open questions and assumptions | None |
| Backlog mapping | SCRUM-63, SCRUM-67, SCRUM-70, SCRUM-126 |

## 5.8 UC-EXP-01 Add an expense manually and split it

| Field | Team entry |
|---|---|
| Use case ID and name | UC-EXP-01 Add an expense manually and split it |
| Goal | Record a shared cost and see the updated balances immediately. |
| Primary actor | ACT-02 Customer |
| Supporting actors | None |
| Trigger | The customer chooses Add expense. |
| Preconditions | The customer is an accepted member of at least one group. |
| Success postconditions | One expense, one split per participant, and the updated pairwise balances are saved in one transaction. Shares add up exactly to the total. Participants get an activity row and, if enabled, a notification. |
| Minimum guarantee | If any part fails, nothing is saved and balances do not move. |
| Priority, status, target, owner | Must; Approved; It4; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Enters a title, an amount and an optional category, and picks the group, an optional event and the payer. |
| 2 | Customer | Picks participants. |
| 3 | System | Autosplits the total evenly or by the group default (UC-EXP-07) and shows each share live. |
| 4 | Customer | Keeps the split or switches to custom amounts or percentages and adjusts. |
| 5 | Customer | Presses Save. |
| 6 | System | Validates membership and amounts, computes shares to the cent, saves the expense, splits and balance changes together, and shows the new expense and balances. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 1a | 1 | Customer has no group | The page offers Create group instead of the form. |
| 1b | 1 | Amount is 0, negative, has more than two decimals, or exceeds 99,999,999.99; or title is empty or over 100 characters | Inline error; the server answers 422. Return to step 1. |
| 2a | 2 | Payer or a participant is not an accepted member | 422. Nothing saved. |
| 4a | 4 | Custom amounts do not add up to the total, or percentages not to 100 | Save disabled with the difference shown; the server rejects with 422 (BR-SPL-03). |
| 4b | 4 | Total does not divide evenly | Leftover cents go to named members and the screen says who (BR-SPL-01). |
| 5a | 5 | Customer cancels | Draft discarded. Nothing saved. |
| 6a | 6 | Balance update fails | Whole transaction rolls back. Generic error. Customer retries. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-SPL-01, BR-SPL-03, BR-GRP-02 |
| Data inputs and outputs | DATA-EXPENSE, DATA-SPLIT, DATA-BALANCE. Test value: $100.00 split three ways is 33.34, 33.33, 33.33. |
| Functional requirements | FR-EXP-01 to FR-EXP-05, FR-SPL-03 to FR-SPL-08, FR-SPL-10, FR-SPL-11 |
| Nonfunctional requirements | NFR-DAT-01, NFR-DAT-04, NFR-PER-01, NFR-SEC-07 |
| Acceptance and test evidence | TC-EXP-01 to TC-EXP-10, TC-EXP-13, TC-GRP-14 |
| Open questions and assumptions | None |
| Backlog mapping | SCRUM-76 to SCRUM-80, SCRUM-82 to SCRUM-84, SCRUM-86, SCRUM-87, SCRUM-138, SCRUM-149 |

## 5.9 UC-EXP-02 Review and assign a read receipt

| Field | Team entry |
|---|---|
| Use case ID and name | UC-EXP-02 Review and assign a read receipt |
| Goal | Turn what the reader found into a correct expense, with each item charged only to the people who had it. |
| Primary actor | ACT-02 Customer |
| Supporting actors | None |
| Trigger | The customer opens a receipt with status `read` and chooses Check the items. |
| Preconditions | The receipt belongs to a group where the customer is an accepted member. |
| Success postconditions | Corrected items, item shares, the expense, its splits and balances are saved in one transaction. The receipt status is `confirmed`. The picture is kept (BR-RCP-02). |
| Minimum guarantee | Cancel saves nothing. Nothing read by the reader reaches a balance without this confirmation. |
| Priority, status, target, owner | Must; Approved; It7; Cole |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | System | Shows store, location, date, every item (name, quantity, unit price, line total), subtotal, tax, tip, fees, discounts and total in editable fields, with a note that AI reading can be wrong. |
| 2 | Customer | Corrects any name, quantity or price. |
| 3 | Customer | Assigns each item to one or more accepted members. |
| 4 | System | Computes each person's share from the assignments, splitting tax, tip, fees and discounts in proportion, and shows the totals. |
| 5 | Customer | Picks the payer and presses Save expense. |
| 6 | System | Saves everything atomically and shows the new expense with its mini receipt. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Corrected prices no longer match the reviewed total | The stale total is cleared. The customer enters the corrected total or the system recomputes from items. |
| 3a | 3 | An item has no one assigned | It is flagged and left out of the expense (FR-EXP-24). |
| 4a | 4 | Items do not add up to the printed total | A warning shows; review continues. |
| 5a | 5 | Customer cancels | Nothing saved. Receipt stays `read`. |
| 6a | 6 | Save fails | Full rollback. Receipt stays `read`. Customer retries. |
| 6b | 6 | Receipt not in `read` state (already confirmed, or still reading) | 409 "Receipt is not ready for confirmation." Nothing changes. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-SPL-02, BR-RCP-02, BR-RCP-03 |
| Data inputs and outputs | DATA-RECEIPT, DATA-ITEM, DATA-EXPENSE, DATA-SPLIT, DATA-BALANCE |
| Functional requirements | FR-EXP-20 to FR-EXP-26 |
| Nonfunctional requirements | NFR-DAT-01, NFR-DAT-04, NFR-SEC-07 |
| Acceptance and test evidence | TC-RCP-06, TC-RCP-07 |
| Open questions and assumptions | None |
| Backlog mapping | SCRUM-124, SCRUM-128, SCRUM-129, SCRUM-134 |

## 5.10 UC-EXP-03 Delete a receipt picture

| Field | Team entry |
|---|---|
| Use case ID and name | UC-EXP-03 Delete a receipt picture |
| Goal | Remove a receipt image for privacy while keeping the expense and its items. |
| Primary actor | ACT-02 Customer who uploaded the receipt, or ACT-03 Group admin |
| Supporting actors | ACT-06 operator (runs the 7-day cleanup for unconfirmed pictures) |
| Trigger | The customer chooses Delete picture on an expense with a receipt. |
| Preconditions | The actor uploaded the receipt or is an admin of its group; reading is finished; the receipt has a stored picture. |
| Success postconditions | The file is deleted and its path cleared. Items, the expense and balances are unchanged. |
| Minimum guarantee | If deletion fails, the picture and its path are kept and an error is shown. |
| Priority, status, target, owner | Should; Approved; It7 (cleanup It10); Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Opens the expense and chooses Delete picture. |
| 2 | System | Asks for confirmation and says the items will be kept. |
| 3 | Customer | Confirms. |
| 4 | System | Deletes the file, clears the path, and shows "Picture deleted. Items kept." |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 1a | 1 | Actor is another member, not the uploader or an admin | 403. Nothing changes. |
| 1b | 1 | Receipt still `uploaded` or `reading` | 409 "Wait until receipt reading is complete." |
| 3a | 3 | Customer cancels | Nothing changes. |
| 4a | 4 | File removal or database commit fails | Original picture restored; error shown. |
| 4b | 1 | A picture is never confirmed | After 7 days the cleanup job deletes it and marks the receipt `abandoned` (BR-RCP-01). |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-RCP-01, BR-RCP-02 |
| Data inputs and outputs | DATA-RECEIPT |
| Functional requirements | FR-EXP-30, FR-EXP-31, FR-EXP-33, FR-EXP-34 |
| Nonfunctional requirements | NFR-DAT-01, NFR-SEC-07 |
| Acceptance and test evidence | TC-RCP-08, TC-RCP-11 |
| Open questions and assumptions | Q-009 |
| Backlog mapping | SCRUM-127, SCRUM-132, SCRUM-137 |

## 5.11 UC-EXP-04 Upload a receipt and have it read

| Field | Team entry |
|---|---|
| Use case ID and name | UC-EXP-04 Upload a receipt and have it read |
| Goal | Capture a receipt without typing every line. |
| Primary actor | ACT-02 Customer |
| Supporting actors | ACT-05 Receipt reader |
| Trigger | The customer chooses Scan receipt in a group. |
| Preconditions | The customer is an accepted member of the group. The reader process is running for the read step. |
| Success postconditions | The file is stored privately (never served from a public path), a receipt row exists, and the reader has set status `read` with structured data, ready for UC-EXP-02. |
| Minimum guarantee | An invalid upload stores no file and no row. A failed read leaves the upload in place, status `failed`, with manual entry offered. Balances never change in this use case. |
| Priority, status, target, owner | Must; Approved; It6 and It7; Cole |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Chooses a file, a gallery photo, or takes a camera photo. Platform-specific instructions are shown. |
| 2 | System | Checks type, size and integrity, stores the file, creates the receipt with status `uploaded`, and shows a success mark. |
| 3 | Reader | Within its 2-second poll, claims the oldest `uploaded` receipt and sets `reading`. |
| 4 | Reader | Sends the picture to the model (INT-002), validates the JSON reply, and saves store, date, items and amounts with status `read`. |
| 5 | System | The status screen, which polls `GET /receipts/{id}`, shows "Read" and offers Check the items (UC-EXP-02). |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Wrong type, over 10 MB, over 25 megapixels, corrupt, encrypted or empty PDF | 413 or 422 with the cause and the fix (for example "Choose a .jpg, .jpeg, or .pdf file."). Nothing stored. Return to step 1. |
| 2b | 2 | More than 20 uploads in a minute from one address | 429 with `Retry-After`. |
| 2c | 2 | Database commit fails after the file is written | The saved file is removed. Nothing kept. |
| 4a | 4 | Reply is not valid JSON, stops early, or has no items, after one retry; or the request errors | Status `failed`. The screen says the upload worked but reading failed, distinct from an upload error, and offers manual entry. |
| 4b | 4 | Items do not add up | Saved as `read` with an arithmetic warning for review. |
| 3a | 3 | Reader process not running | Status stays `uploaded`; the screen keeps waiting. The operator starts `Start_Receipt_Reader.bat`. |
| 4c | 1 | Picture never confirmed | Deleted after 7 days (BR-RCP-01). |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-RCP-01, BR-RCP-03, BR-DATA-01 |
| Data inputs and outputs | DATA-RECEIPT, DATA-ITEM. Test set: 15 synthetic receipts (clean, crumpled, dim, angled, PDF), SCRUM-113. |
| Functional requirements | FR-EXP-10 to FR-EXP-17 |
| Nonfunctional requirements | NFR-PER-02, NFR-REL-01, NFR-SEC-05, NFR-SEC-07 |
| Acceptance and test evidence | TC-RCP-01 to TC-RCP-05, TC-RCP-09, TC-RCP-10 |
| Open questions and assumptions | Q-005, Q-010, D-001, D-003 |
| Backlog mapping | SCRUM-102, SCRUM-103, SCRUM-105 to SCRUM-108, SCRUM-110 to SCRUM-117, SCRUM-123, SCRUM-133 |

## 5.12 UC-EXP-05 Edit or delete an expense

| Field | Team entry |
|---|---|
| Use case ID and name | UC-EXP-05 Edit or delete an expense |
| Goal | Fix a mistake so the ledger is never permanently wrong. |
| Primary actor | ACT-02 Customer who created the expense, or ACT-03 Group admin |
| Supporting actors | Other participants (see the change in balances and activity) |
| Trigger | The customer opens an expense and chooses Edit or Delete. |
| Preconditions | The actor is the expense's creator or a group admin (delete: group admin only). |
| Success postconditions | Edit: new values saved and balances recomputed in one transaction. Delete: expense and splits removed and balances put back, including a refund obligation if part was already repaid. |
| Minimum guarantee | A refused or failed change leaves the expense and balances exactly as before. |
| Priority, status, target, owner | Must; Approved; It7, rule changed Dec 6; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Actor | Opens the expense. Edit and Delete appear only if allowed (`can_edit`, `can_delete`). |
| 2 | Actor | Chooses Edit, changes fields, and saves. |
| 3 | System | Validates as in UC-EXP-01, saves, and recomputes balances. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Actor chooses Delete (group admin) | Confirmation says what is lost. On confirm the expense is removed and balances restored. |
| 2b | 2 | Expense came from a confirmed receipt | Edited through the receipt editor (`PUT /receipts/{id}/confirmed`); `PUT /expenses/{id}` answers 409. |
| 2c | 2 | Actor is neither creator nor admin | 403 before any other check. Nothing changes. |
| 2d | 2 | Change would move the expense to another group | 422. |
| 3a | 3 | Save fails | Rollback. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-EXP-01 |
| Data inputs and outputs | DATA-EXPENSE, DATA-SPLIT, DATA-BALANCE |
| Functional requirements | FR-EXP-32 |
| Nonfunctional requirements | NFR-DAT-02, NFR-DAT-03 |
| Acceptance and test evidence | TC-EXP-15, TC-EXP-18 |
| Open questions and assumptions | Q-017 |
| Backlog mapping | SCRUM-130, SCRUM-135, SCRUM-122 |

## 5.13 UC-EXP-06 Set up a recurring monthly bill

| Field | Team entry |
|---|---|
| Use case ID and name | UC-EXP-06 Set up a recurring monthly bill |
| Goal | Enter rent or utilities once and have them repeat. |
| Primary actor | ACT-02 Customer |
| Supporting actors | ACT-06 operator (runs `python -m scripts.process_recurring_expenses` daily) |
| Trigger | The customer ticks "repeats monthly" and gives a due date on Add expense. |
| Preconditions | As UC-EXP-01. |
| Success postconditions | The expense is saved as a recurrence source. Each run of the job adds exactly one copy per due month with the same participants and split. |
| Minimum guarantee | Running the job twice adds nothing the second time. |
| Priority, status, target, owner | Should; Approved; It8; Mick |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Completes UC-EXP-01 with "repeats monthly" and a due date. |
| 2 | System | Saves the source expense and its next due date. |
| 3 | Operator | Runs the daily job. |
| 4 | System | Adds one copy for each due month not yet added and updates balances. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 1a | 1 | "Repeats monthly" with no due date | 422. |
| 4a | 4 | Due day is 29, 30 or 31 | Uses the month's last day in shorter months (BR-REC-01). |
| 4b | 3 | Job not run for several months | Adds each missed month once (catch-up). |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-REC-01 |
| Data inputs and outputs | DATA-EXPENSE (`repeats_monthly`, `due_date`, `next_due_date`, `recurrence_source_id`) |
| Functional requirements | FR-EXP-06, FR-SPL-01 |
| Nonfunctional requirements | NFR-DAT-01 |
| Acceptance and test evidence | TC-EXP-17 |
| Open questions and assumptions | Q-009 (no scheduler on the laptop; run by hand) |
| Backlog mapping | SCRUM-141, SCRUM-146, SCRUM-149 |

## 5.14 UC-EXP-07 Autosplit with the group default

| Field | Team entry |
|---|---|
| Use case ID and name | UC-EXP-07 Autosplit with the group default |
| Goal | Split a total fairly with no arithmetic. |
| Primary actor | ACT-02 Customer |
| Supporting actors | None |
| Trigger | Participants are picked in UC-EXP-01 step 2. |
| Preconditions | At least one participant. |
| Success postconditions | Each participant has a share; shares add up exactly to the total; leftover cents are named. |
| Minimum guarantee | A split that does not add up is never saved. |
| Priority, status, target, owner | Must; Approved; It4 (saved default It6); Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | System | If the group has a saved default split covering exactly the accepted members and totalling 100%, applies it; otherwise splits evenly. |
| 2 | System | Shows the per-person amounts and any leftover-cent owner. |
| 3 | Customer | Accepts, or switches to manual and adjusts (UC-EXP-01 step 4). |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 1a | 1 | Saved default no longer matches current members | Ignored; even split used. |
| 1b | 1 | Group admin saves a default that does not cover exactly the accepted members or total 100 | 422; previous default kept. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-SPL-01, BR-SPL-03 |
| Data inputs and outputs | DATA-MEMBER (`split_percentage`) |
| Functional requirements | FR-SPL-07, FR-SPL-08, FR-SPL-09, FR-SPL-10 |
| Nonfunctional requirements | NFR-DAT-04 |
| Acceptance and test evidence | TC-EXP-05, TC-EXP-08, TC-EXP-14 |
| Open questions and assumptions | None |
| Backlog mapping | SCRUM-79, SCRUM-84 |

## 5.15 UC-SET-01 Settle up

| Field | Team entry |
|---|---|
| Use case ID and name | UC-SET-01 Settle up |
| Goal | Record that a debt was paid outside the app so the balance is right. |
| Primary actor | ACT-02 Customer (either party) or ACT-03 Group admin |
| Supporting actors | The other party (sees the change; does not confirm) |
| Trigger | The customer chooses Settle up on a balance. |
| Preconditions | The payer owes the recipient in this group. Both are accepted members. |
| Success postconditions | A settlement row exists; the balance drops by the amount; both parties see it in settlement history and Activity. |
| Minimum guarantee | No money moves. A cancelled or rejected settlement changes nothing. |
| Priority, status, target, owner | Must; Approved; It7; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Opens Balances and picks a debt. |
| 2 | Customer | Chooses Settle up and enters the full or a partial amount. |
| 3 | System | Shows a confirmation that says the payment happened outside the app. |
| 4 | Customer | Confirms. |
| 5 | System | Records the settlement and reduces the balance; any remainder stays outstanding. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Amount is 0, negative, or more than the debt | 422 "Settlement cannot exceed the outstanding debt." |
| 2b | 2 | Payer and recipient are the same person | 422. |
| 2c | 2 | Payer does not owe this recipient | 409. |
| 2d | 2 | Actor is neither party nor a group admin | 403. |
| 4a | 4 | Customer cancels | Nothing changes. |
| 5a | 5 | Settlement recorded by mistake | Cannot be undone in the app (BR-SET-01). A new expense can reverse it. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-SET-01 |
| Data inputs and outputs | DATA-SETTLE, DATA-BALANCE |
| Functional requirements | FR-SPL-12 to FR-SPL-17 |
| Nonfunctional requirements | NFR-DAT-01, NFR-SEC-07 |
| Acceptance and test evidence | TC-EXP-11, TC-EXP-16 |
| Open questions and assumptions | Q-016 |
| Backlog mapping | SCRUM-125, SCRUM-131, SCRUM-136 |

## 5.16 UC-BUD-01 Set budget goals and track them

| Field | Team entry |
|---|---|
| Use case ID and name | UC-BUD-01 Set budget goals and track them |
| Goal | Plan monthly spending by category and see overruns, without being blocked. |
| Primary actor | ACT-03 Group admin (group goals) or ACT-02 Customer (personal goals) |
| Supporting actors | Group members (view group goals) |
| Trigger | The actor opens Budgets and chooses a month. |
| Preconditions | Logged in; for group goals, an accepted admin of the group. |
| Success postconditions | A goal revision with a limit and an effective date is saved. Progress shows spent, limit and an over flag for the month. |
| Minimum guarantee | A rejected goal changes nothing. No expense is ever blocked by a goal. |
| Priority, status, target, owner | Must; Approved; It8; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Actor | Picks personal or a group, and a month (`YYYY-MM`). |
| 2 | Actor | Enters a monthly limit for `overall` or a category (1 to 30 characters), optionally per person for a group. |
| 3 | System | Saves the goal revision. |
| 4 | System | Shows progress: spending from the first of the month through the viewed day against the active limit, with an over flag. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Limit is 0, negative or over-precise | 422. |
| 2b | 2 | A non-admin tries to set a group goal | 403. Members can still view. |
| 2c | 2 | Edit uses a past effective date or repeats an existing one | 422 (BR-BUD-02). |
| 4a | 4 | Spending passes the limit | Goal shows over. Expenses still save (BR-BUD-01). |
| 4b | 4 | Goal edited mid-month | The whole month is rescored against the new limit (BR-BUD-02). |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-BUD-01, BR-BUD-02, BR-BUD-03 |
| Data inputs and outputs | DATA-BUDGET |
| Functional requirements | FR-BUD-01 to FR-BUD-06 |
| Nonfunctional requirements | NFR-SEC-07 |
| Acceptance and test evidence | TC-BUD-01, TC-BUD-02, TC-BUD-03 |
| Open questions and assumptions | Q-007, Q-008 |
| Backlog mapping | SCRUM-139, SCRUM-144, SCRUM-150, SCRUM-155 |

## 5.17 UC-ANL-01 View monthly analysis

| Field | Team entry |
|---|---|
| Use case ID and name | UC-ANL-01 View monthly analysis |
| Goal | Learn something about the group's spending the customer did not already know. |
| Primary actor | ACT-02 Customer |
| Supporting actors | None |
| Trigger | The customer opens Monthly Report. |
| Preconditions | Accepted member of the group. |
| Success postconditions | The report shows totals by category and month, each member's paid share versus configured split, and visits and average spend per store from confirmed receipts. |
| Minimum guarantee | A month with no data shows an empty state, never a broken chart or an error. |
| Priority, status, target, owner | Must; Approved; It8; Mick |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Opens Monthly Report and picks a group. |
| 2 | Customer | Picks a month, a month range, or a date range of up to 12 calendar months. |
| 3 | System | Returns totals by category and month, member metrics and store metrics. |
| 4 | System | Shows a category chart and metrics such as "Cole paid 62% though the configured split is 50%" and "Starbucks: 23 visits, average $8.50". |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Range over 12 months or end before start | 422 with the reason. |
| 3a | 3 | No expenses in the range | Zero totals; the page says "No expenses in this range". |
| 3b | 3 | Configured split incomplete | Configured percentage shown as not set. |
| 1a | 1 | Not a member of the group | 403. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-GRP-02 |
| Data inputs and outputs | DATA-EXPENSE, DATA-SPLIT, DATA-RECEIPT (confirmed only) |
| Functional requirements | FR-ANL-01 to FR-ANL-05 |
| Nonfunctional requirements | NFR-PER-01, NFR-SEC-07 |
| Acceptance and test evidence | TC-ANL-01, TC-ANL-02 |
| Open questions and assumptions | None |
| Backlog mapping | SCRUM-140, SCRUM-145, SCRUM-151 |

## 5.18 UC-SOC-01 See activity history

| Field | Team entry |
|---|---|
| Use case ID and name | UC-SOC-01 See activity history |
| Goal | See what happened to money the customer is part of, and nobody else's. |
| Primary actor | ACT-02 Customer |
| Supporting actors | None |
| Trigger | The customer opens Activity. |
| Preconditions | Logged in. |
| Success postconditions | A newest-first list of expenses the customer paid or shares and settlements they paid or received, in groups where they are an accepted member. |
| Minimum guarantee | No other person's private activity is returned. |
| Priority, status, target, owner | Must; Approved; It9; Cole |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Customer | Opens Activity. |
| 2 | System | Lists qualifying expenses and settlements, newest first, with group name and amount. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Nothing qualifies | "Nothing here yet." |
| 2b | 2 | Customer left a group | That group's rows are no longer listed. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-GRP-02 |
| Data inputs and outputs | DATA-EXPENSE, DATA-SETTLE |
| Functional requirements | FR-SOC-01 |
| Nonfunctional requirements | NFR-SEC-07 |
| Acceptance and test evidence | TC-SOC-01 |
| Open questions and assumptions | None |
| Backlog mapping | SCRUM-142, SCRUM-147, SCRUM-154 |

## 5.19 UC-SOC-02 Receive in-app notifications

| Field | Team entry |
|---|---|
| Use case ID and name | UC-SOC-02 Receive in-app notifications |
| Goal | Hear about changes that involve the customer without checking every group. |
| Primary actor | ACT-02 Customer |
| Supporting actors | The customer who made the change (not notified) |
| Trigger | Another member invites the customer, or adds, edits, deletes or confirms an expense, records a settlement, or removes the customer. |
| Preconditions | The customer is involved and the matching preference is on. |
| Success postconditions | A notification row exists for that customer only. The bell shows an unread count. |
| Minimum guarantee | The actor and uninvolved people are never notified. Missing preferences fail closed. |
| Priority, status, target, owner | Should; Approved; It8 and It9; Cole |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Another member | Makes a change that involves the customer. |
| 2 | System | Creates a private activity row and, if the preference is on, a notification. |
| 3 | Customer | Sees the unread badge, opens the bell, and marks one or all read. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Preference off | Activity row only. |
| 3a | 3 | Customer tries to mark another person's notification read | 404. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-GRP-02 |
| Data inputs and outputs | DATA-ACT |
| Functional requirements | FR-SOC-02 |
| Nonfunctional requirements | NFR-SEC-07 |
| Acceptance and test evidence | TC-SOC-02 |
| Open questions and assumptions | None |
| Backlog mapping | SCRUM-142, SCRUM-147, SCRUM-152 |

## 5.20 UC-ADM-01 Site admin login and dashboard

| Field | Team entry |
|---|---|
| Use case ID and name | UC-ADM-01 Site admin login and dashboard |
| Goal | Commerce Bank staff check service health and cannot open customer data. |
| Primary actor | ACT-04 Site admin |
| Supporting actors | None |
| Trigger | Staff open `/admin/login`. |
| Preconditions | An active `admin_users` row exists (first one created with `python -m scripts.make_site_admin`). |
| Success postconditions | An admin session (separate `admin_sessions` table) exists. The dashboard shows uptime, denied attempts, total users and flagged issues, and the refused-access log. |
| Minimum guarantee | A failed login uses the same words as a customer failure. Every refused crossing is logged. No customer field is ever returned. |
| Priority, status, target, owner | Must; Approved; It9; Cole |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Site admin | Enters admin email and password on the admin page. |
| 2 | System | Verifies against `admin_users`, not `users`, and starts an admin session. |
| 3 | System | Shows the four counts. |
| 4 | Site admin | Opens the access log: actor, method, path, reason and time for each refused crossing. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Wrong password, unknown email, or inactive admin | 401 "Invalid email or password." |
| 2b | 2 | More than 15 admin logins in a minute from one address | 429. |
| 4a | 4 | Site admin calls a customer route | 403 and an `admin_access_logs` row. |
| 5a | any | A customer opens an admin route or page | 403, logged, and the Access denied page. |
| 3a | 3 | `flagged_issues` | Always 0 in release 1.0; nothing raises a flag yet. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-ADM-01, BR-ADM-03 |
| Data inputs and outputs | DATA-ADMIN, DATA-ADMINLOG |
| Functional requirements | FR-ADM-01 to FR-ADM-07 |
| Nonfunctional requirements | NFR-SEC-05, NFR-SEC-07 |
| Acceptance and test evidence | TC-ADM-01, TC-ADM-02, TC-ADM-03, TC-SEC-02 |
| Open questions and assumptions | Q-001, Q-002 |
| Backlog mapping | SCRUM-143, SCRUM-148, SCRUM-154 |

## 5.21 UC-ADM-02 Grant or revoke site admin access

| Field | Team entry |
|---|---|
| Use case ID and name | UC-ADM-02 Grant or revoke site admin access |
| Goal | Bring on or remove Commerce Bank staff without database access. |
| Primary actor | ACT-04 Site admin |
| Supporting actors | The staff member being added or removed |
| Trigger | A site admin uses the admin API `POST /admin/users` or `DELETE /admin/users/{id}`. |
| Preconditions | Logged in as an active site admin. |
| Success postconditions | Grant: a new active admin with a hashed password. Revoke: the admin is inactive and all their admin sessions are revoked. |
| Minimum guarantee | There is always at least one active site admin. |
| Priority, status, target, owner | Should; Approved; It10; Lukas |

**Main success scenario**

| Step | Actor or system | Action or response |
|---|---|---|
| 1 | Site admin | Lists admins (`GET /admin/users`). |
| 2 | Site admin | Grants a new admin with email and a password meeting FR-ACC-03. |
| 3 | System | Creates the account and returns id, email and status. |

**Alternate and exception flows**

| Flow ID | Related step | Condition | System behavior and recovery |
|---|---|---|---|
| 2a | 2 | Email already an admin | 409. |
| 2b | 2 | Site admin revokes another admin | Admin marked inactive; sessions revoked. |
| 2c | 2 | Revoke would remove the last active admin | 409 "Cannot revoke the last active admin." |
| 2d | 2 | Caller is not a site admin | 401 or 403, logged. |

**Rules, data, quality and evidence**

| Item | Linked IDs or details |
|---|---|
| Business rules | BR-ADM-02 |
| Data inputs and outputs | DATA-ADMIN |
| Functional requirements | FR-ADM-08 |
| Nonfunctional requirements | NFR-SEC-02 |
| Acceptance and test evidence | TC-ADM-04 |
| Open questions and assumptions | Q-002. The dashboard screen has no grant or revoke buttons yet; staff use the API. |
| Backlog mapping | SCRUM-143, SCRUM-148 |

## 5.22 Functional requirements catalog

Every FR is a single testable statement using "must". Build is the state at commit `c4bbcd2`. IDs not listed were never assigned; retired IDs keep their row so old references resolve.

### Accounts and access (FR-ACC)

| FR ID | Functional requirement | Source or related use cases | Priority | Build | Verification |
|---|---|---|---|---|---|
| FR-ACC-01 | The system must create exactly one account for a new email and a valid password, and must reject a second registration of the same email (case-insensitive) with 409. | UC-ACC-01 | Must | Yes | TC-ACC-01, TC-ACC-02, TC-ACC-06 |
| FR-ACC-02 | The system must reject a malformed email with 422 and must store emails trimmed and lowercase. | UC-ACC-01 flow 2a | Must | Yes | TC-ACC-03, TC-ACC-06 |
| FR-ACC-03 | The server must reject any new or changed password shorter than 8 characters, without an uppercase letter, or without a symbol, with 422. | UC-ACC-01 flow 4a, UC-ACC-03 flow 3c | Must | Yes | TC-ACC-03, TC-ACC-04 |
| FR-ACC-04 | The registration page must show each password rule as met or unmet and must block submission until all rules are met and both entries match. | UC-ACC-01 steps 2 to 4 | Must | Yes | TC-ACC-05 |
| FR-ACC-05 | The system must store passwords only as Argon2 hashes. | Sponsor brief | Must | Yes | TC-ACC-12 |
| FR-ACC-06 | After a successful registration the app must log the new customer in and open Home, or, if that login fails, open the login page with a notice that the account exists. | UC-ACC-01 step 6, flow 6d | Must | Yes | TC-ACC-01, TC-ACC-05 |
| FR-ACC-07 | A correct email and password must create a session and set an HttpOnly, SameSite=Lax cookie. | UC-ACC-02 | Must | Yes | TC-ACC-08 |
| FR-ACC-08 | A login with an unknown email or a wrong password must return 401 with the identical message "Invalid email or password." | UC-ACC-02 flow 2a | Must | Yes | TC-ACC-07 |
| FR-ACC-09 | A session must remain valid across browser restarts until its expiry (default 168 hours, set by `SESSION_EXPIRE_HOURS`) or logout. | UC-ACC-02 | Must | Yes | TC-ACC-08, TC-ACC-09 |
| FR-ACC-10 | Log out must revoke the session server-side and clear the cookie. | UC-ACC-02 step 5 | Must | Yes | TC-ACC-08 |
| FR-ACC-11 | A customer should be able to reset a forgotten password. | Stretch goal | Should | No (deferred, Q-011) | TC-ACC-16 |
| FR-ACC-12 | Every internal page must redirect a visitor without a valid session to `/login` without revealing whether the page exists. | UC-GST-01 | Must | Yes | TC-ACC-11 |
| FR-ACC-13 | An expired or revoked session must be treated exactly like no session. | UC-GST-01 flow 2a | Must | Yes | TC-ACC-09 |
| FR-ACC-14 | A customer must be able to view and change their display name. | UC-ACC-03 | Must | Yes | TC-ACC-13 |
| FR-ACC-15 | An email change must take effect only after a verification token, valid 30 minutes, is confirmed. | UC-ACC-03 flow 3b | Must | Yes | TC-ACC-14 |
| FR-ACC-16 | A password change must require the current password and must revoke all of the customer's sessions. | UC-ACC-03 flow 3c | Must | Yes | TC-ACC-10 |
| FR-ACC-17 | A customer must be able to turn each of the four notification preferences on or off, and invalid profile input must save nothing. | UC-ACC-03 | Must | Yes | TC-ACC-13, TC-ACC-15 |
| FR-ACC-18 | A customer must be able to upload a JPEG, PNG or WebP profile photo up to 2 MB, which is stored as a 256 px JPEG readable only by its owner. | UC-ACC-03 flow 3a | Should | Yes | TC-ACC-17 |

### Groups and events (FR-GRP)

| FR ID | Functional requirement | Source or related use cases | Priority | Build | Verification |
|---|---|---|---|---|---|
| FR-GRP-01 | A logged-in customer must be able to create a group with a name of 1 to 100 characters and becomes its admin and an accepted member. | UC-GRP-01 | Must | Yes | TC-GRP-01, TC-GRP-02 |
| FR-GRP-02 | A group's type must be one of roommate, partner, family or outing; any other value is rejected with 422. | UC-GRP-01 flow 1a | Must | Yes | TC-GRP-01, TC-GRP-02 |
| FR-GRP-03 | An accepted member must be able to invite another registered customer by email; an email with no account is rejected with 404 and no invitation. | UC-GRP-01 step 3, flow 3a | Must | Yes | TC-GRP-04, TC-GRP-05 |
| FR-GRP-04 | An invitee must see each pending invitation on Home. | UC-GRP-01 step 4 | Must | Yes | TC-GRP-04 |
| FR-GRP-05 | A duplicate invitation, or an invitation to an existing member, must be rejected with 409. | UC-GRP-01 flow 3b | Must | Yes | TC-GRP-05 |
| FR-GRP-06 | Cancelling group creation must save nothing. | UC-GRP-01 flow 2a | Must | Yes | TC-GRP-03 |
| FR-GRP-07 | Only the invitee must be able to accept or decline; a declined invitee is not a member. | UC-GRP-01 flows 4a, 4b | Must | Yes | TC-GRP-06, TC-GRP-07 |
| FR-GRP-08 | Any accepted member must be able to list the group's members and their status; a non-member gets 403. | UC-GRP-02 step 1 | Must | Yes | TC-GRP-08 |
| FR-GRP-09 | Removing a member must check that member's balance in the group before removing. | UC-GRP-02 step 3 | Must | Yes | TC-GRP-10 |
| FR-GRP-10 | A member with a zero balance must be removed immediately by a group admin. | UC-GRP-02 step 4 | Must | Yes | TC-GRP-09 |
| FR-GRP-11 | A member with a nonzero balance must be removed only when the admin repeats the request with explicit confirmation; otherwise 409. | UC-GRP-02 flow 3a | Must | Yes | TC-GRP-10 |
| FR-GRP-12 | Only a group admin must be able to remove another member, and a sole admin must not be able to remove themself. | UC-GRP-02 flows 2a, 2b | Must | Yes | TC-GRP-11 |
| FR-GRP-13 | An accepted member must be able to create an event with a name and all or some accepted members. | UC-GRP-03 | Must | Yes | TC-GRP-12 |
| FR-GRP-14 | An expense must be taggable with at most one event of its own group. | UC-GRP-03 step 4 | Must | Yes | TC-GRP-14 |
| FR-GRP-15 | An event with zero members, a non-member, a pending member or a duplicate member must be rejected with 422. | UC-GRP-03 flows 1a, 1b | Must | Yes | TC-GRP-13 |
| FR-GRP-16 | A customer's group list must come from the server so it is the same on every device. | UC-GRP-01 step 5 | Must | Yes | TC-GRP-15 |

### Expenses and receipts (FR-EXP)

| FR ID | Functional requirement | Source or related use cases | Priority | Build | Verification |
|---|---|---|---|---|---|
| FR-EXP-01 | An expense must have a title of 1 to 100 characters, an amount greater than 0 with at most two decimals and at most 99,999,999.99, a payer, one or more participants, and an optional category and event. | UC-EXP-01 | Must | Yes | TC-EXP-01, TC-EXP-02, TC-EXP-03 |
| FR-EXP-02 | An accepted member must be able to list a group's expenses newest first; a non-member gets 403. | UC-EXP-01 | Must | Yes | TC-EXP-13 |
| FR-EXP-03 | Saving an expense must save its splits and balance changes in the same database transaction. | UC-EXP-01 step 6 | Must | Yes | TC-EXP-01, TC-EXP-09 |
| FR-EXP-04 | A customer with no group must be offered Create group instead of the expense form. | UC-EXP-01 flow 1a | Must | Yes | TC-EXP-01 (screen) |
| FR-EXP-05 | Cancelling Add expense must discard the draft and save nothing. | UC-EXP-01 flow 5a | Must | Yes | TC-EXP-08 (screen) |
| FR-EXP-06 | A recurring bill must be added at most once per due month, with the same participants and split. | UC-EXP-06 | Should | Yes | TC-EXP-17 |
| FR-EXP-10 | A customer must be able to upload a receipt as JPEG or PDF from a file, a gallery or the camera. | UC-EXP-04 step 1 | Must | Yes | TC-RCP-01 |
| FR-EXP-11 | An accepted upload must be stored outside any public path and create a receipt with status `uploaded`. | UC-EXP-04 step 2 | Must | Yes | TC-RCP-01, TC-RCP-09 |
| FR-EXP-12 | The upload screen must show a success mark and then the receipt's status. | UC-EXP-04 steps 2, 5 | Must | Yes | TC-RCP-01 |
| FR-EXP-13 | The reader must extract store, location, date, items (name, quantity, unit price, line total), subtotal, tax, tip, fees, discounts and total. | UC-EXP-04 step 4 | Must | Yes (fallback reader) | TC-RCP-03 |
| FR-EXP-14 | Reader output must be validated against a strict schema before it is saved. | UC-EXP-04 step 4 | Must | Yes | TC-RCP-03 |
| FR-EXP-15 | The customer must be able to see a receipt's status: uploaded, reading, read or failed. | UC-EXP-04 step 5 | Must | Yes | TC-RCP-03 |
| FR-EXP-16 | An upload that is not JPEG or PDF, larger than 10 MB, larger than 25 megapixels, corrupt, encrypted or empty must be rejected with 413 or 422, a cause and a fix, and must store nothing. | UC-EXP-04 flow 2a | Must | Yes | TC-RCP-02 |
| FR-EXP-17 | A read that returns invalid output after one retry, stops early, finds no items, or errors must set status `failed`, keep the upload, and offer manual entry, with a message distinct from an upload failure. | UC-EXP-04 flow 4a | Must | Yes | TC-RCP-04 |
| FR-EXP-20 | The review screen must show every extracted field in an editable control. | UC-EXP-02 step 1 | Must | Yes | TC-RCP-06 |
| FR-EXP-21 | The customer must be able to correct any item's name, quantity and unit price before saving. | UC-EXP-02 step 2 | Must | Yes | TC-RCP-06 |
| FR-EXP-22 | Each item must be assignable to one or more accepted members of the receipt's group. | UC-EXP-02 step 3 | Must | Yes | TC-RCP-06 |
| FR-EXP-23 | Item shares must add up to the item's line total to the cent (BR-SPL-02). | UC-EXP-02 step 4 | Must | Yes | TC-RCP-06 |
| FR-EXP-24 | An item with no one assigned must be flagged and left out of the expense. | UC-EXP-02 flow 3a | Must | Yes | TC-RCP-06 |
| FR-EXP-25 | Cancelling review must save nothing and leave the receipt `read`. | UC-EXP-02 flow 5a | Must | Yes | TC-RCP-07 |
| FR-EXP-26 | Confirming review must save items, shares, the expense, its splits and balances atomically and set status `confirmed`. | UC-EXP-02 step 6 | Must | Yes | TC-RCP-07 |
| FR-EXP-30 | The receipt's uploader or a group admin must be able to delete its picture once reading is finished, while its items and expense stay; anyone else gets 403. | UC-EXP-03 | Should | Yes | TC-RCP-08 |
| FR-EXP-31 | Picture deletion must ask for confirmation stating that the items are kept. | UC-EXP-03 step 2 | Should | Yes | TC-RCP-08 |
| FR-EXP-32 | The expense's creator or a group admin must be able to edit an expense; only a group admin must be able to delete it; both must recompute balances in the same transaction. | UC-EXP-05 | Must | Yes | TC-EXP-15, TC-EXP-18 |
| FR-EXP-33 | If picture deletion fails, the picture and its path must be kept and an error shown. | UC-EXP-03 flow 4a | Should | Yes | TC-RCP-08 |
| FR-EXP-34 | The cleanup job must delete unconfirmed pictures older than 7 days, mark the receipt `abandoned`, keep extracted data, and continue after a single failure. | UC-EXP-03 flow 4b, BR-RCP-01 | Should | Yes (job); not scheduled (Q-009) | TC-RCP-11 |

### Splits, balances and settlement (FR-SPL)

| FR ID | Functional requirement | Source or related use cases | Priority | Build | Verification |
|---|---|---|---|---|---|
| FR-SPL-01 | A recurring bill's copies must keep the source expense's participants and split method. | UC-EXP-06 | Should | Yes | TC-EXP-17 |
| FR-SPL-02 | Retired. Standalone split creation is covered by UC-EXP-01 (CHG-003). | Old UC-03 | n/a | n/a | n/a |
| FR-SPL-03 | The system must support even, custom-amount and percentage split methods. | UC-EXP-01 step 4 | Must | Yes | TC-EXP-01, TC-EXP-06, TC-EXP-07 |
| FR-SPL-04 | Custom amounts that do not add up exactly to the total must be rejected with 422. | BR-SPL-03 | Must | Yes | TC-EXP-06 |
| FR-SPL-05 | Retired. Covered by FR-EXP-05 (cancel discards the draft). | Old UC-03 | n/a | n/a | n/a |
| FR-SPL-06 | Percentages must total exactly 100, and the computed amounts must add up exactly to the total. | BR-SPL-03 | Must | Yes | TC-EXP-06, TC-EXP-07 |
| FR-SPL-07 | Autosplit must divide the total evenly across the selected participants. | UC-EXP-07 | Must | Yes | TC-EXP-01 |
| FR-SPL-08 | Leftover cents must go to named participants, one cent each, and be shown. | BR-SPL-01 | Must | Yes | TC-EXP-05 |
| FR-SPL-09 | A group admin must be able to save a default split that covers exactly the accepted members and totals 100%, and autosplit must use it while it stays valid. | UC-EXP-07 step 1 | Should | Yes | TC-EXP-14 |
| FR-SPL-10 | The customer must be able to switch from autosplit to manual amounts before saving. | UC-EXP-07 step 3 | Must | Yes | TC-EXP-08 |
| FR-SPL-11 | Opposite debts between two members in one group must net to a single balance. | UC-EXP-01 | Must | Yes | TC-EXP-10, TC-DAT-02 |
| FR-SPL-12 | The Balances page must show, per group and overall, who owes the customer and whom the customer owes. | UC-SET-01 step 1 | Must | Yes | TC-EXP-11 |
| FR-SPL-13 | Either party to a debt, or a group admin, must be able to record a settlement without the other party confirming. | BR-SET-01 | Must | Yes | TC-EXP-16 |
| FR-SPL-14 | A partial settlement must leave the remainder outstanding. | UC-SET-01 step 5 | Must | Yes | TC-EXP-16 |
| FR-SPL-15 | A settlement of 0, a negative amount, more than the debt, or to oneself must be rejected with 422. | UC-SET-01 flows 2a, 2b | Must | Yes | TC-EXP-16 |
| FR-SPL-16 | A cancelled settlement must change nothing. | UC-SET-01 flow 4a | Must | Yes | TC-EXP-16 |
| FR-SPL-17 | The settle screen must state that the payment happened outside the app, and the system must move no money. | BR-SET-01 | Must | Yes | TC-EXP-16 |

### Budgets and analysis (FR-BUD, FR-ANL)

| FR ID | Functional requirement | Source or related use cases | Priority | Build | Verification |
|---|---|---|---|---|---|
| FR-BUD-01 | A group admin must be able to set a monthly limit for a group for `overall` and for any category, and every accepted member must be able to view it. | UC-BUD-01 | Must | Yes | TC-BUD-01 |
| FR-BUD-02 | Expense and goal categories must be free text of 1 to 30 characters, normalized to lowercase single-spaced, with `overall` reserved. | UC-BUD-01 step 2, UC-EXP-01 | Must | Yes | TC-BUD-01, TC-EXP-02 |
| FR-BUD-03 | A customer must be able to set personal monthly goals measured against their own shares. | UC-BUD-01 | Must | Yes | TC-BUD-01 |
| FR-BUD-04 | A group goal must optionally apply per person, reporting each member's progress. | UC-BUD-01 step 2 | Should | Yes | TC-BUD-01 |
| FR-BUD-05 | Saving an expense must succeed when it puts spending over a goal, and the goal must show as over. | BR-BUD-01 | Must | Yes | TC-BUD-02 |
| FR-BUD-06 | A mid-month goal edit must rescore the whole month, and an edit with a past or duplicate effective date must be rejected. | BR-BUD-02 | Must | Yes | TC-BUD-03 |
| FR-ANL-01 | An accepted member must be able to request a group's analysis for a month, a month range or a date range of at most 12 calendar months, with totals by category and by month. | UC-ANL-01 | Must | Yes | TC-ANL-01 |
| FR-ANL-02 | Analysis must report each member's paid amount and percentage, share amount and percentage, and configured split percentage. | UC-ANL-01 step 4 | Must | Yes | TC-ANL-01 |
| FR-ANL-03 | Analysis must report visits, total and average spend per store from confirmed receipts. | UC-ANL-01 step 4 | Must | Yes | TC-ANL-01 |
| FR-ANL-04 | The report page must show a category chart and a month or range picker. | UC-ANL-01 steps 2, 4 | Must | Yes | TC-ANL-01 |
| FR-ANL-05 | A range with no expenses must return zero totals and show "No expenses in this range". | UC-ANL-01 flow 3a | Must | Yes | TC-ANL-02 |
| FR-ANL-06 | Spending advice. | Could | Could | Cut (CHG-012) | n/a |

### Activity, notifications, admin, pages and API (FR-SOC, FR-ADM, FR-PAGE, FR-API)

| FR ID | Functional requirement | Source or related use cases | Priority | Build | Verification |
|---|---|---|---|---|---|
| FR-SOC-01 | Activity must list, newest first, only expenses the caller paid or shares and settlements the caller paid or received, in groups where the caller is an accepted member. | UC-SOC-01 | Must | Yes | TC-SOC-01 |
| FR-SOC-02 | An involved member other than the actor must receive an in-app notification for invitations, expense changes, receipt confirmations, settlements and removals when the matching preference is on, and only that member can read or mark it. | UC-SOC-02 | Should | Yes | TC-SOC-02 |
| FR-SOC-03 | Comments and emoji reactions on expenses. | Could | Could | Cut (CHG-012) | n/a |
| FR-ADM-01 | Site staff must log in on `/admin/login`, checked against `admin_users` and not `users`, with a separate session table. | UC-ADM-01 | Must | Yes | TC-ADM-01 |
| FR-ADM-02 | A failed admin login must return the same 401 text as a customer login failure. | UC-ADM-01 flow 2a | Must | Yes | TC-ADM-01 |
| FR-ADM-03 | The admin dashboard must return exactly four counts (uptime seconds, denied attempts, total users, flagged issues) and no customer field. | BR-ADM-01 | Must | Yes | TC-ADM-02 |
| FR-ADM-04 | The admin access log must list refused crossings with actor, method, path, reason and time, newest 100, without customer identifiers. | BR-ADM-03 | Must | Yes | TC-ADM-02 |
| FR-ADM-05 | A site admin calling a customer route must get 403 and the attempt must be logged. | UC-ADM-01 flow 4a | Must | Yes | TC-ADM-03 |
| FR-ADM-06 | The first site admin must be created by `python -m scripts.make_site_admin`, which never prints the password. | UC-ADM-01 preconditions | Must | Yes | TC-ADM-01 |
| FR-ADM-07 | A customer calling an admin route must get 403, the attempt must be logged, and the browser must show Access denied. | UC-ADM-01 flow 5a | Must | Yes | TC-ADM-03 |
| FR-ADM-08 | An active site admin must be able to list, grant and revoke site admins; revoking must end the target's sessions; the last active admin must not be revocable. | UC-ADM-02 | Should | Yes (API) | TC-ADM-04 |
| FR-PAGE-01 | The product must provide Login, Register, Home, Settings and at least two further pages, each reachable from navigation once logged in. | Sponsor brief | Must | Yes | TC-ACC-11, Selenium walkthrough |
| FR-API-01 | The API must publish an OpenAPI description and an interactive page at `/api/docs`. | Stretch goal | Should | Yes | TC-SEC-06 (`test_api_docs`) |

---

# 6 Nonfunctional requirements

Every NFR states its operating conditions, a target and a verification method. "Measured" gives the latest result and where it came from. The Dec 6 measurements ran on commit `c4bbcd2` in a 2-vCPU Linux workspace with a single Uvicorn worker, local PostgreSQL 16 and the `seed_monthly_report.py` data (7 users, 3 groups, 262 expenses). They will be repeated on the demo laptop before the demo (section 8.1). Dec 7 results carry their date. They are team-reported manual checks and Cole's reader run (Test Reports section 2.6). The Dec 7 accessibility scan, 390 px check and dependency audits are Test Reports section 2.7.

| ID | Category | Requirement and measure | Verification | Priority | Measured (Dec 6) |
|---|---|---|---|---|---|
| NFR-SEC-01 | Security | Any deployment reachable from another machine, including the demo laptop on the room network, must serve the app only over HTTPS (plain HTTP redirected or not served) and must set `COOKIE_SECURE=true` so the session cookie carries `Secure`. A laptop used only from its own browser at `127.0.0.1` may use plain HTTP (CHG-014, CHG-016). | Configuration review; Set-Cookie header; a plain-HTTP request from another device (TC-SEC-05) | Must | Met on the demo laptop (Dec 7, team-reported): Vite and Uvicorn use a local certificate, 4 devices connected over HTTPS, `COOKIE_SECURE=true`. Plain-HTTP behavior not reported. |
| NFR-SEC-02 | Security | Passwords must be stored only as Argon2 hashes, enforced on the server by FR-ACC-03, and must never appear in storage, logs or error responses. | Database inspection, `test_validation_does_not_echo_secret`, log review | Must | Pass |
| NFR-SEC-03 | Security | Every request body must be validated by a schema; invalid input must return 422 without echoing the submitted values. | `test_it10_final_hardening`, schema tests | Must | Pass |
| NFR-SEC-04 | Security | Every route except health, docs, register, login, logout and email-token confirmation must return 401 without a valid session, and a test must fail if a new route omits the authentication dependency. | `test_protected_routes_declare_authentication`; probe | Must | Pass. Probe: `GET /groups` and `GET /admin/summary` without a cookie returned 401. |
| NFR-SEC-05 | Security | Per client address in a 60-second window: at most 15 customer logins, 15 admin logins, 10 registrations and 20 receipt uploads; the next request must get 429 with `Retry-After`. | `test_it10_rate_limit`; probe | Must | Pass. Probe: 15 bad logins returned 401, the 16th 429 with `Retry-After: 60`. |
| NFR-SEC-06 | Security | No secret (database password, verification secret, reader API key) may be committed; `.env` files must be git-ignored and `.env.example` must hold placeholders only. | `git grep` before each merge | Must | Pass |
| NFR-SEC-07 | Security and privacy | A customer must receive no data about a group where they are not an accepted member, and no other customer's activity or notifications; a site admin must receive no customer record. Each route has a negative authorization test. | Negative tests in every route file, `test_admin_boundary`, `test_users_privacy` | Must | Pass. `GET /users` returns 404. |
| NFR-SEC-08 | Security | The security checklist in the Test Plan must have no open Blocker or Major item at delivery. | Checklist review | Must | Pass with recorded exceptions (plain-HTTP check on the demo laptop not reported, single-process rate limit) |
| NFR-PRIV-01 | Privacy | The application and every demonstration must use fabricated financial data and must not request bank credentials, card numbers or account numbers. | Repository, database and demo review | Must | Pass |
| NFR-DAT-01 | Data integrity | Every multi-row write (expense, receipt confirmation, settlement, edit, delete, upload) must commit fully or not at all. | Rollback tests (TC-EXP-09, TC-RCP-07, TC-RCP-10) | Must | Pass |
| NFR-DAT-02 | Data integrity | Any expense must be correctable or removable by an authorized user so entered data is never permanently wrong. | TC-EXP-15, TC-EXP-18 | Must | Pass |
| NFR-DAT-03 | Data integrity | Deleting an expense that was partly repaid must leave a refund obligation equal to the repaid amount. | `test_delete_after_repayment_creates_refund_obligation` | Must | Pass |
| NFR-DAT-04 | Data integrity | Money must be stored as `NUMERIC(10,2)` and computed in whole cents; shares must add up exactly to totals. | Split calculator tests | Must | Pass |
| NFR-PER-01 | Performance | With at least 4 devices signed in and using the app at the same time on the demo laptop, every page loads and every save completes with 0 errors. Headroom check: 10 simultaneous signed-in users for 60 seconds on the demo dataset, each looping over groups, balances, group expenses, activity, analysis and one new expense, with a 95th-percentile response at most 1 s for reads and at most 2 s for writes, and 0 errors. | Manual run on the demo laptop; `e2e/loadcheck.py` (TC-PER-01) | Must | Pass. Demo laptop, Dec 7: 4 devices at once, no errors (team-reported; timings not recorded). Workspace, Dec 6: 3,054 requests, 0 errors, p95 344 ms overall, reads p95 at most 305 ms, `POST /expenses` p95 451 ms, max 717 ms. |
| NFR-PER-02 | Accuracy | On the 15-receipt synthetic test set, the connected reader must get at least 90% of line items fully right (name recognizable, quantity and line total exact). | Manual run (TC-RCP-05) | Must | Target met on Cole's run (Dec 7). Cole reported 95.7% on his last tuned run of the local Qwen reader, about 47% untuned, on his own setup. Qwen is the demo reader, but its adapter is not in the repo at `34f4cea`; the Haiku fallback is unmeasured. Per-condition figures and the scoring rule were not reported. |
| NFR-REL-01 | Reliability | A reader failure must leave the receipt `failed` with the upload kept and manual entry available; a database outage must return a generic 5xx without a stack trace and `/health` must report it. | TC-RCP-04, reader tests | Must | Pass (reader 40 tests) |
| NFR-CMP-01 | Compatibility | Every screen must render without horizontal scrolling at 390 px width. | Browser check at 390 px (Playwright and the Selenium walkthrough) | Must | Pass. Dec 7: no horizontal scroll on 21 screens at 390 px; the account avatar is fully visible (Test Reports 2.7). |
| NFR-CMP-02 | Compatibility | Tap targets on phone layouts must be at least 44 by 44 px. | Manual measurement in browser tools | Should | Not measured |
| NFR-CMP-03 | Compatibility | Core flows must work in current Chrome, Edge, Firefox and Safari on desktop, and Chrome on Android and Safari on iOS. | Manual smoke test per browser | Must | Chrome and Edge desktop, Chrome Android checked; others not recorded |
| NFR-CMP-04 | Compatibility | Below 768 px, navigation must collapse into the mobile menu. | Selenium walkthrough | Must | Pass |
| NFR-A11Y-01 | Accessibility | Every form control must have a programmatic label and every error must use `role="alert"`. | Vitest `a11y.js` helpers, axe | Must | Pass |
| NFR-A11Y-02 | Accessibility | An axe-core scan with the WCAG 2.1 A and AA rules must report 0 violations on every screen. | axe-core run (TC-A11Y-01) | Must | Pass. Dec 7: 0 violations on 21 screens (axe-core 4.14.0, WCAG 2.0 and 2.1 A and AA) after two label fixes in `b484d57` (Test Reports 2.7). |
| NFR-A11Y-03 | Accessibility | Every interactive control in UC-ACC-01, UC-EXP-01, UC-EXP-02, UC-SET-01 and UC-BUD-01 must be reachable and operable by keyboard alone with a visible focus indicator. | Keyboard walkthrough (TC-A11Y-02) | Must | Pass (Dec 7, team-reported). The focus-ring and dialog-inert fixes are in `34f4cea`. |
| NFR-A11Y-04 | Accessibility | A screen-reader pass (NVDA on Windows or VoiceOver) must complete the same five use cases without help. | Manual (TC-A11Y-02) | Should | Pass (Dec 7, team-reported) |
| NFR-USE-01 | Usability | At least 4 of 5 first-time users, given only the login, must add an expense to a group within 3 minutes without help. | Usability test (TC-USE-01) | Must | In progress. 1 of 5 sessions (Dec 7): under 3 minutes, unaided. Sessions 2 to 5 go in a separate usability document. Owner Xander. |
| NFR-QUA-01 | Maintainability | Every built Must requirement must have an automated test that can fail; the backend, reader and frontend suites must pass with zero failures before merge to `main`. Tools are pytest and Vitest (CHG-010). | Suite results | Must | Pass. Backend 376 passed, frontend 686 passed in 47 files, reader 40 passed. |
| NFR-QUA-02 | Documentation | The user guide must describe every built screen and the API. | Document review | Must | Pass ([userguide.md](userguide.md)) |
| NFR-MNT-01 | Maintainability | Every schema change must be an Alembic migration and the chain must have exactly one head. | `test_alembic_has_a_single_head` | Must | Pass |
| NFR-MNT-02 | Maintainability | The frontend must use exactly one CSS framework (Bootstrap 5). | `package.json` review | Must | Pass |

## 6.1 Additional interface quality requirements

| NFR ID | Quality requirement and measure | Related use cases | Verification |
|---|---|---|---|
| NFR-UI-01 | Every error message must name the cause and the next action (for example "The receipt exceeds the upload size limit. Choose a smaller file."). | UC-EXP-04, UC-EXP-01, UC-ACC-01 | Review of every 4xx `detail`; `test_invalid_upload_reports_cause_and_action` |
| NFR-UI-02 | An upload failure and a reading failure must use different words and different screens. | UC-EXP-04 | `receiptScreens.test.jsx` |
| NFR-UI-03 | Any screen that shows reader output must say AI reading can be wrong and must be editable before save. | UC-EXP-02 | `receiptReview.test.jsx` |
| NFR-UI-04 | The settle screen must say the payment happened outside the app. | UC-SET-01 | `settleUp.test.jsx` |
| NFR-UI-05 | Destructive actions (delete expense, delete picture, remove member) must ask for confirmation that names what is lost and what is kept. | UC-EXP-05, UC-EXP-03, UC-GRP-02 | `expenseEditDelete.test.jsx`, `deletePicture.test.jsx`, `groupSettings.test.jsx` |

---

# 7 Data and external interfaces

## 7.1 Data requirements

| Data ID | Entity or data | Important fields and validation | Ownership, privacy and retention | Related use cases |
|---|---|---|---|---|
| DATA-USER | User account (`users`) | Unique email stored lowercase; name; Argon2 hash; `email_verified`; `pending_email`; four notification flags | Owned by the customer. Private. Kept until account deletion, which is deferred (Q-003). Password never stored in plain text. | UC-ACC-01 to UC-ACC-03 |
| DATA-SESSION | Session (`sessions`) | SHA-256 hash of a random token, expiry, revoked flag | System. Expires after `SESSION_EXPIRE_HOURS` (168). Revoked on logout or password change. | UC-ACC-02, UC-GST-01 |
| DATA-PHOTO | Profile photo file | JPEG, PNG or WebP up to 2 MB in; 256 px JPEG out, under `uploads/profile_photos/` (git-ignored) | Owner only. Deleted on `DELETE /profile/photo`. | UC-ACC-03 |
| DATA-GROUP | Group (`groups`) | Name 1 to 100; type in roommate, partner, family, outing; creator | Group admin. Visible to accepted members only. Kept. | UC-GRP-01 |
| DATA-MEMBER | Membership (`user_groups`) | `invite_status` in pending, accepted, declined; `is_admin`; `split_percentage` (saved default) | Group admin manages; invitee answers. Removed on member removal. | UC-GRP-01, UC-GRP-02, UC-EXP-07 |
| DATA-EVENT | Event (`events`, `event_members`) | Name; at least one accepted, unique member | Group. Deleted with the group. | UC-GRP-03 |
| DATA-EXPENSE | Expense (`expenses`) | Group (required), event (optional), title 1 to 100, amount `NUMERIC(10,2)` greater than 0, payer, creator, category 1 to 30 and not `overall`, due date, `repeats_monthly`, recurrence source; unique per source and due date | Group. Creator or admin edits, admin deletes (BR-EXP-01). Kept. | UC-EXP-01, UC-EXP-05, UC-EXP-06 |
| DATA-SPLIT | Split (`splits`, `expense_splits`) | Participant, amount in cents | With the expense. | UC-EXP-01 |
| DATA-BALANCE | Balance (`balances`) | Group, `user_1_id` less than `user_2_id`, `indebted_party` one of the two, debt at least 0 | Group. Changed only inside expense, receipt, settlement, edit or delete transactions. | UC-EXP-01, UC-SET-01 |
| DATA-SETTLE | Settlement (`settlements`) | Group, payer, recipient (different), amount greater than 0 and at most the debt, recorder, time | The two parties and the group. No undo. Kept. | UC-SET-01 |
| DATA-RECEIPT | Receipt (`receipts`) | Group, uploader, file path (private), file type, size, status in uploaded, reading, read, failed, confirmed, abandoned; store, location, date, subtotal, tax, tip, fees, discounts, total; linked expense | Group members. Picture: unconfirmed 7 days (BR-RCP-01); confirmed until a user deletes it (BR-RCP-02). Extracted data kept. | UC-EXP-02 to UC-EXP-04 |
| DATA-ITEM | Receipt item and shares (`items`, `receipt_items`, item assignments) | Quantity greater than 0, unit price at least 0, line total equals quantity times unit price, position; shares greater than 0 | With the receipt. | UC-EXP-02 |
| DATA-BUDGET | Budget and goal revisions (`budgets`, `budget_items`) | Owner is a group or a user (exactly one); period `YYYY-MM`; category; limit greater than 0; effective date; per-person flag; append-only revisions | Group goals: group admin writes, members read. Personal: owner only. Kept. | UC-BUD-01 |
| DATA-ACT | Activity and notifications | Recipient, event type, group, read flag, time | Recipient only. Kept. | UC-SOC-01, UC-SOC-02 |
| DATA-ADMIN | Site admin (`admin_users`, `admin_sessions`) | Unique email, Argon2 hash, active flag, created by | Operators. Never joined to customer data. Revoked, not deleted. | UC-ADM-01, UC-ADM-02 |
| DATA-ADMINLOG | Refused-access log (`admin_access_logs`; the legacy `admin_access_log` table is still counted) | Actor id, method, path, reason, time | System. Shown to site admins without customer identifiers. Kept; no purge in release 1.0. | UC-ADM-01 |

Prohibited data in every entity: real bank credentials, card numbers, account numbers and real customer data (BR-DATA-01).

## 7.2 External interfaces

| Interface ID | System or service | Purpose and contract | Authentication, data and failure behavior | Owner |
|---|---|---|---|---|
| INT-001 | Browser to API | REST over HTTP JSON at `/api` (Vite proxy) to Uvicorn port 8000. Amounts as decimal strings. Errors as `{"detail": ...}`. Status codes 200, 201, 401, 403, 404, 409, 413, 422, 429. Unversioned during the course; contract in OpenAPI at `/openapi.json`. | Session cookie `access_token` (HttpOnly, SameSite=Lax). Same-origin through the proxy. On 401 the client goes to login. | Lukas |
| INT-002 | Reader to model service (fallback) | Anthropic Messages API, streaming. Model `claude-haiku-5-5`, effort medium, thinking disabled, `max_tokens` 64,000. Sends one content block (the receipt JPEG after OpenCV crop and deskew of a copy, or the PDF unchanged) and a fixed prompt. Receives JSON validated by a strict Pydantic schema with extra fields forbidden. | API key in `RECEIPT_READER_API_KEY` in `temporary-reader/.env` (git-ignored), sent over HTTPS. **Information sent:** the receipt file and prompt only; no name, email, group, password or session. **Timeout:** SDK default 600 s; no transport retry (`max_retries=0`). **Retry:** one more attempt on a bad or truncated reply. **Failure:** receipt `failed`, error logged, worker continues; optional call cap `RECEIPT_READER_MAX_CALLS`. Stuck `reading` receipts need a manual reset (Q-010). | Cole |
| INT-003 | Reader to database | Polls every 2 s, claims the oldest `uploaded` receipt with `SELECT ... FOR UPDATE SKIP LOCKED` and sets `reading`, then writes items and amounts and sets `read`, or sets `failed`. Uses the backend's own models and `DATABASE_URL` from `backend/.env`. | Same database credentials as the backend. Writes only to receipt rows it claimed. | Cole |
| INT-004 | Reader to local model (demo reader) | Qwen3.5-2B Q4_K_M (4-bit, LoRA-tuned) on the GPU with RapidOCR on the CPU, behind an adapter that returns the same JSON as INT-002 and keeps the same validation and arithmetic check. | No data leaves the laptop. No API key. Cole reported 95.7% tuned on his own setup; re-measure through the adapter (NFR-PER-02). Runs on the demo laptop; adapter commit due Dec 7 (Q-005, CHG-017). | Cole |
| INT-005 | Operator scripts | `python -m scripts.cleanup_receipt_pictures` and `python -m scripts.process_recurring_expenses`, daily, from `backend/` with its virtual environment; `python -m scripts.make_site_admin <email>` once. | Database credentials from `backend/.env`. Each script is safe to re-run. No scheduler is configured on the demo laptop (Q-009). | Mick |
| INT-006 | Email | Not connected. Email-change verification tokens are demo-only; invitations and notifications are in-app. | n/a | Lukas |
| INT-007 | Bank or payment network | None, by design. | n/a | n/a |

---

# 8 Traceability and sprint mapping

## 8.1 Requirements traceability matrix

Story IDs are Jira SCRUM keys. Design components are named as in [systemarchitecture.md](systemarchitecture.md) section 6. Test cases are in [testspec.md](testspec.md). Status is the result on commit `c4bbcd2` (Dec 6 run, section 2.5 of [testreports.md](testreports.md)).

| Use case or requirement | Scenario or statement | Story | Sprint | Design component | Test case | Status |
|---|---|---|---|---|---|---|
| UC-ACC-01 | Main flow; flows 2a, 4a, 4b, 6a | SCRUM-11, SCRUM-13, SCRUM-16 | It1 | `routes/auth`, `schemas/auth`, `core/security`, Register page | TC-ACC-01 to TC-ACC-06, TC-ACC-12 | Pass |
| UC-ACC-02 | Main flow; flows 2a, 3a | SCRUM-12, SCRUM-15, SCRUM-31, SCRUM-37 | It1, It2 | `routes/auth`, `api/dependencies`, `sessions` | TC-ACC-07 to TC-ACC-09 | Pass |
| UC-ACC-02 flow 2b, UC-ACC-01 flow 6b | Rate limit | SCRUM-157 | It10 | `api/rate_limit` | TC-SEC-03 | Pass |
| UC-ACC-03 | Name, email, password, preferences, photo | SCRUM-33 to SCRUM-36, SCRUM-38, SCRUM-40 | It2, Dec 6 | `routes/profile`, Settings page | TC-ACC-10, TC-ACC-13 to TC-ACC-15, TC-ACC-17 | Pass |
| UC-GST-01 | Redirect and 401 | SCRUM-32, SCRUM-39 | It2 | `RequireAuth`, `get_current_user` | TC-ACC-11, TC-SEC-01, TC-SEC-06 | Pass |
| UC-GRP-01 | Create, invite, answer | SCRUM-62, SCRUM-64, SCRUM-65, SCRUM-68, SCRUM-71 | It3 | `routes/groups`, `routes/invitations` | TC-GRP-01 to TC-GRP-07, TC-GRP-15 | Pass |
| UC-GRP-02 | Removal and balance check | SCRUM-66, SCRUM-69 | It3 | `routes/memberships` | TC-GRP-08 to TC-GRP-11 | Pass |
| UC-GRP-03 | Event and tag | SCRUM-63, SCRUM-67, SCRUM-70, SCRUM-126 | It3, It7 | `routes/events`, `expense_validation` | TC-GRP-12 to TC-GRP-14 | Pass |
| UC-EXP-01 | Save with split; rollback | SCRUM-76 to SCRUM-80, SCRUM-82 to SCRUM-84 | It4 | `routes/expenses`, `split_calculator`, `expense_validation`, `expense_persistence` | TC-EXP-01 to TC-EXP-10, TC-EXP-13 | Pass |
| UC-EXP-07 | Autosplit and default | SCRUM-79, SCRUM-84 | It4, It6 | `split_calculator`, `routes/groups` split-default | TC-EXP-05, TC-EXP-08, TC-EXP-14 | Pass |
| UC-EXP-04 | Upload and validation | SCRUM-102, SCRUM-105, SCRUM-106, SCRUM-108, SCRUM-112 | It6 | `routes/receipts`, Receipt upload page | TC-RCP-01, TC-RCP-02, TC-RCP-09, TC-RCP-10 | Pass |
| UC-EXP-04 | Read and failed read | SCRUM-107, SCRUM-111, SCRUM-133 | It6, It7 | Reader process (`temporary-reader/worker.py`, `reader.py`) | TC-RCP-03, TC-RCP-04 | Pass (unit, fake client) |
| NFR-PER-02 | Reader accuracy at least 90% | SCRUM-113, SCRUM-123 | It6, It7 | Reader process | TC-RCP-05 | Target met outside the app (95.7%) |
| UC-EXP-02 | Review, assign, confirm | SCRUM-124, SCRUM-128, SCRUM-129, SCRUM-134 | It7 | `receipt_items`, `receipt_confirmation`, Review page | TC-RCP-06, TC-RCP-07 | Pass |
| UC-EXP-03 | Delete picture; 7-day cleanup | SCRUM-127, SCRUM-132, SCRUM-137 | It7, It10 | `receipt_management`, `services/receipt_cleanup` | TC-RCP-08, TC-RCP-11 | Pass; job run by hand Dec 7 (Q-009) |
| UC-EXP-05 | Edit (creator or admin), delete (admin) | SCRUM-122, SCRUM-130, SCRUM-135 | It7, Dec 6 | `expense_mutations`, `receipt_confirmation` | TC-EXP-15, TC-EXP-18 | Pass |
| UC-EXP-06 | Recurring bill | SCRUM-141, SCRUM-146 | It8 | `services/recurring_expenses`, `recurrence_rules` | TC-EXP-17 | Pass |
| UC-SET-01 | Full and partial settlement | SCRUM-125, SCRUM-131, SCRUM-136 | It7 | `routes/settlements`, Balances page | TC-EXP-11, TC-EXP-16 | Pass |
| UC-BUD-01 | Goals, over flag, mid-month rule | SCRUM-139, SCRUM-144, SCRUM-150, SCRUM-155 | It8 | `routes/budgets`, `budget_rules`, Budgets page | TC-BUD-01 to TC-BUD-03 | Pass |
| UC-ANL-01 | Range, metrics, empty state | SCRUM-140, SCRUM-145, SCRUM-151 | It8 | `routes/analysis`, `analysis_rules`, Report page | TC-ANL-01, TC-ANL-02 | Pass |
| UC-SOC-01 | Private activity | SCRUM-142, SCRUM-147, SCRUM-154 | It9 | `routes/activity`, Activity page | TC-SOC-01 | Pass |
| UC-SOC-02 | Private notifications | SCRUM-142, SCRUM-147, SCRUM-152 | It8, It9 | `routes/activity` notifications, `activity_notification_rules`, bell | TC-SOC-02 | Pass |
| UC-ADM-01 | Login, counts, boundary | SCRUM-143, SCRUM-148, SCRUM-154 | It9 | `routes/admin`, `admin_boundary`, admin pages | TC-ADM-01 to TC-ADM-03, TC-SEC-02 | Pass |
| UC-ADM-02 | Grant and revoke | SCRUM-143, SCRUM-148 | It10 | `routes/admin` users | TC-ADM-04 | Pass |
| NFR-SEC-04, NFR-SEC-07 | Route authorization regression | SCRUM-14, SCRUM-157 | It1, It10 | `get_current_user`, `require_site_admin` | TC-SEC-01, TC-SEC-02, TC-SEC-06 | Pass |
| NFR-PER-01 | 4 devices on the laptop; 10-user script | SCRUM-159 | It10 | API and database | TC-PER-01 | Pass (script Dec 6; laptop Dec 7) |
| NFR-A11Y-02 to NFR-A11Y-04 | Scan, keyboard, screen reader | SCRUM-158 | It10 | Web client | TC-A11Y-01, TC-A11Y-02 | Pass (scan, keyboard and screen reader Dec 7) |
| NFR-USE-01 | 4 of 5 users in 3 minutes | SCRUM-163 | It10 | Web client | TC-USE-01 | 1 of 5 sessions |
| NFR-QUA-01 | All suites green | SCRUM-161 | It10 | All | Test Reports 2.5 | Pass |

## 8.2 Sprint backlog mapping

Iterations are one week, Monday to Friday. The Jira sprint names in the export differ from the iteration numbers for some early stories; the iteration below is the one in which the work merged. The Jira export in the repository is a mid-November snapshot, so the result column comes from the repository at `c4bbcd2`, not from Jira.

| Story or task | Use case slice | Acceptance criteria | Iteration | Owner | Result |
|---|---|---|---|---|---|
| SCRUM-11, SCRUM-13 | UC-ACC-01 main, 2a, 4a, 4b, 6a | Given a new email and `Aaaaaaa!`, when registering, then 201 and a hashed row; a duplicate gives 409 | It1 | Cole, Lukas | Done |
| SCRUM-12, SCRUM-15 | UC-ACC-02 main, 2a | Wrong email and wrong password give the same 401 text | It1 | Cole, Lukas | Done |
| SCRUM-31, SCRUM-32, SCRUM-39 | UC-ACC-02 persistence, UC-GST-01 | Cookie survives a restart; no cookie gives 401 and a redirect | It2 | Lukas, Cole | Done |
| SCRUM-33 to SCRUM-38, SCRUM-40 | UC-ACC-03 | Email change only after token; password change needs current password | It2 | Lukas, Mick, Cole | Done |
| SCRUM-62 to SCRUM-72 | UC-GRP-01 to UC-GRP-03 | Bad type 422; non-zero balance removal needs confirm; zero-member event 422 | It3 | Mick, Lukas, Cole, Xander | Done |
| SCRUM-76 to SCRUM-87 | UC-EXP-01, UC-EXP-07 | $100.00 three ways is 33.34, 33.33, 33.33; mismatched custom 422; failure rolls back | It4 | Mick, Lukas, Cole, Xander | Done |
| SCRUM-91 to SCRUM-98 | Prototype demo | Seeded logins work; nothing breaks at phone width | It5 | All | Done |
| SCRUM-102 to SCRUM-117 | UC-EXP-04 | Wrong type 422 with cause; over 10 MB 413; read failure distinct from upload failure | It6 | Mick, Lukas, Cole, Xander | Done |
| SCRUM-118 | NFR-SEC-02 | Server rejects a password without a capital or symbol | It6 | Xander | Done |
| SCRUM-124, SCRUM-128, SCRUM-129, SCRUM-134 | UC-EXP-02 | $10.00 over three people is 3.34, 3.33, 3.33; unassigned item excluded; cancel saves nothing | It7 | Mick, Lukas, Cole | Done |
| SCRUM-125, SCRUM-131, SCRUM-136 | UC-SET-01 | $20.00 of $50.00 leaves $30.00; over the debt 422 | It7 | Mick, Lukas, Cole | Done |
| SCRUM-122, SCRUM-130, SCRUM-135 | UC-EXP-05 | Deleting a $40.00 split restores both balances | It7 | Xander, Lukas, Cole | Done; creator-edit rule added Dec 6 |
| SCRUM-126 | UC-GRP-03 step 4 | Expense carries an optional event of its own group | It7 | Mick | Done |
| SCRUM-127, SCRUM-132, SCRUM-137 | UC-EXP-03 | Picture deleted, items kept; failure restores picture | It7, It10 | Mick, Lukas, Cole | Done; cleanup job It10 |
| SCRUM-133, SCRUM-111, SCRUM-107 | UC-EXP-04 read | Bad reply after one retry is `failed` | It6, It7 | Cole, Lukas | Done; Qwen adapter commit Dec 7 (CHG-017) |
| SCRUM-113, SCRUM-123 | NFR-PER-02 | 15 receipts, at least 90% of items right | It6, It7 | Xander | Test set done; Cole's tuned Qwen run 95.7%; in-app run open |
| SCRUM-138, SCRUM-144, SCRUM-149 | UC-EXP-01 category, UC-BUD-01 | Category 1 to 30 characters; `overall` reserved | It8 | Mick, Lukas, Cole | Done |
| SCRUM-139, SCRUM-150, SCRUM-155 | UC-BUD-01 | Over goal never blocks; mid-month edit rescores the month | It8 | Mick, Cole, Xander | Done |
| SCRUM-140, SCRUM-145, SCRUM-151 | UC-ANL-01 | Range over 12 months 422; empty range shows the empty state | It8 | Mick, Lukas, Cole | Done |
| SCRUM-141, SCRUM-146 | UC-EXP-06 | Second run on the same day adds nothing | It8 | Mick, Lukas | Done |
| SCRUM-142, SCRUM-147, SCRUM-152 | UC-SOC-01, UC-SOC-02 | Outsider sees nothing; actor not notified | It8, It9 | Mick, Lukas, Cole | Done |
| SCRUM-143, SCRUM-148, SCRUM-154 | UC-ADM-01, UC-ADM-02 | Dashboard has four counts and no email; customer on admin route gets 403 and a log row | It9, It10 | Mick, Lukas, Xander | Done |
| SCRUM-157 | NFR-SEC-01 to NFR-SEC-08 | Rate limits, route-authentication test, secrets check | It10 | Lukas | Done; HTTPS on the demo laptop Dec 7 (CHG-016) |
| SCRUM-158 | NFR-A11Y-02 to NFR-A11Y-04 | 0 axe violations; keyboard and screen-reader pass | It10 | Cole | Done Dec 7 |
| SCRUM-159 | NFR-PER-01 | 4 devices on the laptop; 10-user script with p95 at most 1 s reads, 2 s writes | It10 | Mick | Done: script Dec 6, laptop Dec 7 |
| SCRUM-160 | F2 source package | Repository runs from the README on a clean laptop | It10 | Mick | In progress |
| SCRUM-161 | NFR-QUA-01 | All suites green, Test Report final | It10 | Xander | Done Dec 6 |
| SCRUM-162 | NFR-QUA-02, effort document | User Guide and Team Effort Estimation final | It10 | Xander | Done Dec 7 |
| SCRUM-163 | F1 presentation | Recorded demo of every core use case, presented on Zoom Dec 11 (CHG-018) | Delivery | Xander | In progress |

## 8.3 Prioritization

Must items form the MVP: the core ledger (accounts, groups, expenses, splits, balances), receipt capture with mandatory review, settlement, budgets, analysis, activity and the admin privacy boundary. They were sequenced by dependency: authentication and schema (It1 to It2) gate everything; groups (It3) gate expenses (It4); the split engine gates receipts (It6 to It7) and analysis (It8). Should items (recurring bills, notifications, picture deletion, grant and revoke) were built only after their Must neighbours were green. Could items (comments, reactions, advice) were cut at the Dec 2 freeze. When the schedule slipped one to two weeks against the Charter (Q-013, CHG-007), Could and then Should items were the release valve; no Must was cut. The receipt reader was sequenced early (It6) despite later business value because it carried the most technical risk.

---

# 9 Review and change control

## 9.1 Review checklist

- [x] Every actor has at least one goal and every in-scope goal maps to a use case (section 2.3).
- [x] Each detailed use case has a goal, trigger, priority, owner, preconditions, main success scenario, numbered alternate and exception flows, minimum guarantee and success postconditions (sections 5.1 to 5.21).
- [x] Use cases describe behavior and outcomes without unnecessary screen or database design.
- [x] Functional requirements are testable and use stable FR identifiers (section 5.22).
- [x] Security, privacy, usability, performance, accessibility and reliability NFRs have measurable targets and verification methods (section 6).
- [x] Use cases, FRs and NFRs link to sprint stories and test cases by stable identifier (section 8).
- [x] All examples, fixtures, screenshots and demonstrations use fabricated financial data (BR-DATA-01).
- [x] Every open question is closed or has an owner and a target (section 1.5).

## 9.2 Change requests and decisions

| Change ID | Requested change and reason | Affected IDs | Decision and approver | Date / sprint |
|---|---|---|---|---|
| CHG-001 | Separate Create Account and Login; different goals and flows (instructor feedback). | UC-ACC-01, UC-ACC-02 | Approved; Xander, team review Dec 6 | Dec 2 / It10 |
| CHG-002 | Event is an optional tag on an expense, not a second ledger. | UC-GRP-03, FR-GRP-14, DATA-EXPENSE | Approved; Mick and team; architecture ADR-05 | Oct 26 / It5; built It7 |
| CHG-003 | Merge old UC-03 "Create split payment" into UC-EXP-01 and UC-EXP-06; a split never exists without an expense. | FR-SPL-02, FR-SPL-05 retired | Approved; team review Dec 6 | Dec 6 / It10 |
| CHG-004 | Settlement recorded by either party or a group admin, without confirmation. | BR-SET-01, FR-SPL-13 | Approved; team | Nov 19 / It7 |
| CHG-005 | The expense's creator may also edit; delete stays admin-only. | BR-EXP-01, FR-EXP-32, UC-EXP-05 | Approved; team | Dec 6 / It10 |
| CHG-006 | Mid-month goal edits rescore the whole month. | BR-BUD-02, FR-BUD-06 | Approved; team | Dec 6 / It10 |
| CHG-007 | Final delivery is Dec 7, 2026 (Charter m8 said Dec 2). | Charter m8, Project Plan M8, R-8 | Approved; Xander as document owner, confirmed against the course schedule | Dec 6 |
| CHG-008 | Target reader is local Qwen with RapidOCR (sponsor token-cost feedback); Haiku 5.5 temporary reader is the fallback and the connected reader at delivery. | Q-005, INT-002, INT-004, NFR-PER-02 | Approved; team | Dec 6 |
| CHG-009 | Set measurable targets: NFR-PER-01, NFR-PER-02, NFR-USE-01, upload limit 10 MB. | NFR-PER-01, NFR-PER-02, NFR-USE-01, FR-EXP-16 | Approved; Xander, team review Dec 6 | Dec 6 |
| CHG-010 | Use pytest and Vitest instead of unittest. | NFR-QUA-01, Charter constraint | Approved; team (ADR-04) | Oct 29 / It5 |
| CHG-011 | Remove `GET /users`, which listed every email without login. | NFR-SEC-07 | Approved; Lukas | Dec 2 / It9 |
| CHG-012 | Cut comments, reactions and advice (Could) at the feature freeze. | FR-SOC-03, FR-ANL-06 | Approved; team | Dec 2 / It9 |
| CHG-013 | Defer account deletion; shared expenses must stay for other members. | Q-003 | Deferred; team | Dec 6 |
| CHG-014 | Run the final demo on one team laptop over `127.0.0.1`; HTTPS applies only to a host reachable from another machine. | NFR-SEC-01, Q-013 | Approved; team | Dec 6 |
| CHG-015 | NFR-PER-01 names the demo audience: at least 4 devices on the demo laptop at once. The 10-user script stays as a headroom check. | NFR-PER-01, TC-PER-01 | Approved; Xander | Dec 7 |
| CHG-016 | The demo laptop serves the app over HTTPS with a local certificate on Vite and Uvicorn, so other devices on the room network can use it, with `COOKIE_SECURE=true`. NFR-SEC-01 now covers the laptop and accepts plain HTTP not being served as well as a redirect. Supersedes the `127.0.0.1`-only part of CHG-014. | NFR-SEC-01, NFR-SEC-08, Q-013, TC-SEC-05 | Approved; Xander | Dec 7 |
| CHG-017 | The live demo uses the Qwen reader (Qwen3.5-2B Q4_K_M with RapidOCR) on the laptop; Cole commits the adapter Dec 7. Haiku 5.5 in `temporary-reader/` stays as the fallback. Supersedes the "connected reader at delivery" part of CHG-008. | Q-005, D-003, INT-004, NFR-PER-02 | Approved; team | Dec 7 |
| CHG-018 | The final presentation is Friday Dec 11 on Zoom (slot 4), with a recorded demo video. Dec 7 stays the delivery date for documents and source. The video is recorded on the demo laptop with the Qwen reader. | M8, ADR-16, SCRUM-163 | Approved; team, per Prof. Jawad's presentation schedule | Dec 7 |

## 9.3 Review record

| Review field | Entry |
|---|---|
| Owner and last updated | Xander McKie, Dec 7, 2026 |
| Reviewers | Cole Hanson (frontend and reader), Mick Leinbach (database), Lukas Viskovic (backend): reviewed and approved Dec 6, 2026. Xander McKie (requirements lead and tester). |
| Status and target | Approved baseline 2.0 for release 1.0 (Dec 7, 2026). Versions 2.1 and 2.2 record the Dec 7 results and CHG-015 to CHG-017. |
| Decision or follow-up | Approved. NFR-PER-01, NFR-A11Y-03 and NFR-A11Y-04 met Dec 7. NFR-A11Y-02 and NFR-CMP-01 met Dec 7 on every screen, and Q-009 is closed. Follow-ups: NFR-USE-01 sessions 2 to 5 (Xander); Qwen adapter commit Dec 7 and an NFR-PER-02 re-run from the repo (Cole); plain-HTTP check on the demo laptop (Xander). |

---

# Appendix A: Reusable detailed use case form

Copy this form for any new use case. Replace each bracketed prompt.

| Field | Team entry |
|---|---|
| Use case ID and name | [UC-AREA-## goal-oriented verb phrase] |
| Goal | [Actor value] |
| Primary actor | [Actor ID and role] |
| Supporting actors | [Roles or external systems] |
| Trigger | [Starting event] |
| Preconditions | [Required prior state] |
| Success postconditions | [State after success] |
| Minimum guarantee | [State preserved after failure] |
| Priority, status, target, owner | [Entries] |

Main success scenario, alternate and exception flows, and the rules, data, quality and evidence table follow the layout of section 5.1.

# Appendix B: Former identifiers

Older documents, Jira tickets and test cases may use the version 1.0 numbering. This table resolves them.

| Former ID (v1.0) | Former title | Current ID |
|---|---|---|
| UC-01 | Create Account / Login | UC-ACC-01 and UC-ACC-02 |
| UC-02 | Receipt Bill Upload | UC-EXP-04 |
| UC-03 | Create split payment | UC-EXP-01 and UC-EXP-06 (CHG-003) |
| UC-04 | Create Group | UC-GRP-01 |
| UC-05 | Add/Remove Group Member | UC-GRP-01 (add by invitation) and UC-GRP-02 (remove) |
| UC-06 | Create Event | UC-GRP-03 |
| UC-07 | Add expense manually | UC-EXP-01 |
| UC-08 | Review and Assign Extracted Receipt Data | UC-EXP-02 |
| UC-09 | Autosplit Expense | UC-EXP-07 |
| UC-10 | Settle Debt | UC-SET-01 |
| UC-11 | Set budget categories and goals | UC-BUD-01 |
| UC-12 | View monthly analysis and metrics | UC-ANL-01 |
| UC-13 | Manage profile / settings | UC-ACC-03 |
| UC-14 | Delete uploaded receipt | UC-EXP-03 |
| UC-15 | Admin login / access | UC-ADM-01 and UC-ADM-02 |
| UC-16 | Guest access | UC-GST-01 |
| OI-01 to OI-32 | Open issues | Section 1.5 (Q-001 to Q-017) where still relevant; the rest were answered in Iterations 1 to 8 and recorded on their Jira tickets |
