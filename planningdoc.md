# Project Plan: Shared Expense Management Tool

*CS451R Agile Software Engineering Capstone · Required document 3*

| Document field | Team entry |
|---|---|
| Project title | Shared Expense Management Tool |
| Team name | LCMX Inc. (confirmed) |
| Team members | Colton "Cole" Hanson (frontend, receipt reader), Mick Leinbach (database), Lukas Viskovic (backend), Xander McKie (testing, documentation, Figma designs) |
| Student document owner | Xander McKie |
| Instructor | Shah, Syed Jawad Hussain |
| Sponsor or client | Commerce Bank mentors |
| Version and date | 2.4, December 7, 2026 |
| Approval status | Approved by the team (section 14). Repository baseline `main` at `34f4cea`. |

> Repository: <https://github.com/Colton-Hanson/LCMX-Inc.> · Backlog: Jira (SCRUM project) · Companion documents: [Charter](projectcharter.md), [Requirements](projectrequirements.md), [Architecture](systemarchitecture.md), [Team Effort Estimation](teameffortestimation.md), [Test Plan](testplan.md).

## Revision history

| Version | Date | Author | Summary of change | Reviewer or approval |
|---|---|---|---|---|
| 0.1 | Oct 15, 2026 | Xander McKie | First project plan baselined from the Charter, Requirements and Iteration Plan | Team |
| 1.0 | Oct 29, 2026 | Xander McKie | Reformatted to the course template; status to Oct 29; open-issue answers and Sprint 4 results | Pending team review |
| 1.1 | Nov 24, 2026 | Xander McKie | Status moved to the Iteration 7 build | Pending team review |
| 1.2 | Dec 2, 2026 | Xander McKie | Activity and site-admin screens in the repository | Pending team review |
| 2.0 | Dec 6, 2026 | Xander McKie | Answers the instructor's feedback. Capacity table filled with each member's reported hours, absences and usable hours; It6 to It10 effort estimated; planned versus actual compared. Delivery date confirmed as Dec 7 and the Charter, milestones, schedule, risks and delivery plan reconciled to it (CHG-007). Roadmap, backlog, risks and issues updated to the repository at `c4bbcd2`; resolved issues closed. Team name confirmed. Student review recorded. | Reviewed and approved Dec 6, 2026 by Xander McKie (student reviewer); team approval of the Requirements and Architecture the same day |
| 2.1 | Dec 7, 2026 | Xander McKie | Mick's reported hours (2 to 3 a week) added to capacity and planned versus actual; R-18 and I-12 closed. | Xander McKie |
| 2.2 | Dec 7, 2026 | Xander McKie | Merged `main` at `34f4cea`. Dec 7 results: keyboard and screen-reader pass and 4-device laptop load check passed; Cole's tuned Qwen run 95.7% outside the app; 1 of 5 usability sessions. M7, R-1, R-5, R-11 and I-11 updated. | Xander McKie |
| 2.3 | Dec 7, 2026 | Xander McKie | HTTPS on the demo laptop (CHG-016) and Qwen as the live demo reader (CHG-017). Delivery sprint dependencies and adjustment rule updated; R-17 updated; R-19 and R-20 added. | Xander McKie |
| 2.4 | Dec 7, 2026 | Xander McKie | M8 split: documents and code Dec 7, presentation on Zoom Dec 11 with a recorded demo (CHG-018). Cleanup run (I-10). Dec 7 scan, 390 px check and dependency audits. R-19 and the adjustment rule reworded for the video. | Xander McKie |

## Contents

1. [Plan overview](#1-plan-overview)
2. [Release strategy](#2-release-strategy)
3. [Backlog and work breakdown](#3-backlog-and-work-breakdown)
4. [Estimation and capacity](#4-estimation-and-capacity)
5. [Schedule and dependencies](#5-schedule-and-dependencies)
6. [Sprint operating plan](#6-sprint-operating-plan)
7. [Roles and responsibilities](#7-roles-and-responsibilities)
8. [Communication plan](#8-communication-plan)
9. [Quality plan](#9-quality-plan)
10. [Risks and issues](#10-risks-and-issues)
11. [Change and configuration control](#11-change-and-configuration-control)
12. [Progress tracking](#12-progress-tracking)
13. [Tools and environments](#13-tools-and-environments)
14. [Review and submission](#14-review-and-submission)

---

# 1 Plan overview

## 1.1 Product goal and minimum viable product

**Product goal:** *Collaborative finance for people who actually share their lives.* Roommates, partners, families and groups on an outing record shared costs, split them fairly, see who owes whom, and let an AI read their receipts so they do not type every line.

**Minimum viable product (MVP):** register and log in; create a group and events; add an expense with an even, custom or percentage split; see balances; upload a receipt, have it read, review and assign the items; record a settlement; set budget goals; see the monthly report; activity; and the admin privacy boundary. It works on a phone and a PC. These are the Must use cases in [Requirements](projectrequirements.md) section 4.2, and all of them are in the repository at `c4bbcd2`.

**Stretch (only after every Must is done and tested):** Web API documentation (done), AI receipt reading (done with the fallback reader), formal ADA audit (partial), self-hosted password reset (deferred).

**Out of scope:** bank access, real money movement, enforcement of budget rules, a native mobile app, admin access to individual customer data, comments, reactions and advice (cut), account deletion (deferred).

## 1.2 Planning approach and planning horizon

Adaptive planning in one-week iterations, Monday to Friday, from Iteration 0 (Sep 23) to Iteration 10 (Nov 30 to Dec 4), with final delivery on **Monday, December 7, 2026** (CHG-007). The next iteration was planned in detail as Jira stories with hours; the two after it as estimated goals; later work stayed at roadmap level. At each Friday close-out the team moved unfinished stories back to the backlog and re-planned. When the schedule slipped, Could items were cut first, then Should; no Must was cut.

**Where we are (Dec 6):** every Must use case is in `main` at `c4bbcd2` and verified: backend 376 tests, frontend 686 tests, reader 40 tests, all passing; a 10-user load check passed its target. **Dec 7:** `main` moved to `34f4cea` (accessibility fixes); the keyboard and screen-reader pass and a 4-device load check on the demo laptop passed; Cole's tuned Qwen run reached 95.7% outside the app; 1 of 5 usability sessions ran. The laptop serves HTTPS to the demo devices, and the live demo uses the Qwen reader. What remains is the Qwen adapter commit (Cole), the presentation, usability sessions 2 to 5, and the Q-009 cleanup run.

## 1.3 Priorities, constraints and assumptions

| Type | Statement | Why it matters | How the team responded |
|---|---|---|---|
| Priority | Core ledger first: users, groups, expenses, splits, balances (Charter Obj-1) | Everything else reads or writes it | Built It1 to It4 |
| Priority | Human review of every AI-extracted value (Obj-3) | Wrong balances destroy trust | Review screen shipped with receipts (It7) |
| Priority | Tests written with the code (Obj-10) | Late testing hides regressions | Every story's Done includes a test |
| Constraint | Final delivery Dec 7, 2026 | Fixed course calendar | Scope cut before dates moved |
| Constraint | PostgreSQL, hashed passwords, exactly one CSS framework, phone and PC | Sponsor brief | Fixed technical choices (Architecture ADR-01 to ADR-03) |
| Constraint | Thanksgiving week (It9, Nov 23 to 27) has three working days | Reduced capacity | Planned at about 60% (section 4.3) |
| Assumption | An image-reading model is available | Receipt feature depends on it | Held: Qwen on the demo laptop (CHG-017); Haiku 5.5 fallback in the repo (ADR-12) |
| Assumption | All test data is synthetic | Sponsor brief | Held |
| Assumption | All four members are available each week | Capacity | Held, at lower hours than planned (section 4.3) |

---

# 2 Release strategy

## 2.1 Major deliverables and milestones

The Charter's original dates for m3 to m8 were one to two weeks earlier than the Iteration Plan. On Dec 6 the team confirmed Dec 7 as the delivery date and updated the Charter's m8 to match (CHG-007, Charter section 6.2). The "Planned" column is the date the plan used; "Actual" is when the exit criteria were met in `main`.

| ID | Deliverable or milestone | Evidence | Charter target | Planned | Actual | Owner | Reviewer | Status |
|---|---|---|---|---|---|---|---|---|
| M1 | Use cases written and reviewed | 16 use cases | Sep 18 | Sep 18 | Sep 16 | Team | Instructor | Done |
| M2 | Foundations | Charter, requirements, architecture drafted; repo and environments | Sep 25 | Sep 25 | Sep 25 | Xander | Team | Done |
| M3 | Accounts and database | Schema, register, login, hashing, sessions, guest redirect, profile, test harness | Oct 2 | Oct 9 | Oct 9 | Lukas, Mick | Xander | Done |
| M4 | Core ledger | Groups, events, members, expenses, all split methods, autosplit, balances | Oct 16 | Oct 23 | Oct 27 | Lukas | Xander | Done |
| P | Prototype demo | Demo and Figma screens | none | Oct 30 | Oct 30 | Team | Sponsor | Done |
| M5 | Receipts | Upload, AI reading to JSON, review and assign, failed upload and failed read, picture deletion | Oct 30 | Nov 13 | Nov 24 | Cole, Lukas | Xander | Done (fallback reader; Cole's tuned Qwen run 95.7% outside the app) |
| M6 | Money, insight, admin | Settle, budgets, analysis, activity, notifications, admin boundary; feature freeze | Nov 13 | Nov 27 | Dec 4 (freeze Dec 2) | Team | Xander | Done |
| M7 | Hardening | Full test pass and report; security and ADA checklists; load check; User Guide | Nov 27 | Dec 4 | Dec 7 | Team | Xander | Done; usability sessions 2 to 5 open |
| M8 | Final delivery | Documents and source files Dec 7; final presentation on Zoom Dec 11 (slot 4) with a recorded demo of all core features (CHG-018) | Dec 7 (was Dec 2); presentation Dec 11 | | | Xander | Instructor, sponsor | Documents and code due Dec 7; presentation planned |

**Required documents:** 1 Project Charter, 2 Requirements Specification, 3 Project Plan (this file), 4 System Architecture, 5 Test Documentation (plan, specification, reports), 6 Team Effort Estimation, 7 User Guide; plus F1 final presentation and F2 source files.

## 2.2 Release and sprint roadmap

| Iteration | Dates | Sprint goal | Planned demonstrable outcome | Main dependencies | Review evidence | Result |
|---|---|---|---|---|---|---|
| It0 | Sep 23 to 25 | Warm-up | Repo runs from the README; backlog in Jira; ERD and first migrations; reader research | None | README, Jira | Met |
| It1 | Sep 28 to Oct 2 | Auth foundation | Register and log in with hashing and generic errors | ERD | Auth tests | Met |
| It2 | Oct 5 to 9 | Sessions, profile, guest handling | Persistent sessions, profile, route guards | It1 | Auth and profile tests | Met |
| It3 | Oct 12 to 16 | Groups, events, membership | Create group, invite, accept or decline, remove with balance check, create event; Figma style guide | Auth | Group and event tests | Met |
| It4 | Oct 19 to 23 | Manual expenses, splits, balances | Three split methods and the Balances page; Figma prototype | Groups | 108 backend tests at handoff | Met (merged Oct 27) |
| It5 | Oct 26 to 30 | Prototype demo | Seeded demo; bug fixes; recorded demo and mockups | It4 | Demo Oct 30, sponsor feedback | Met |
| It6 | Nov 2 to 6 | Receipt upload and AI reading | Upload a photo or PDF, distinct upload and read errors; edit and delete routes | Reader choice | Upload tests | Partly met; reader landed Nov 21 |
| It7 | Nov 9 to 13 | Review and assign; settle debt | Review screen, settle up, picture deletion | It6 tables | Review and settlement tests | Met Nov 19 to 24 |
| It8 | Nov 16 to 20 | Budgets, goals, analysis, recurring bills | Budget screens, monthly report with empty state, recurring bills | Expense data | Budget and analysis tests | Met late: backend Dec 4, screens Dec 6 |
| It9 | Nov 23 to 27 (3 days) | Admin, activity, freeze | Admin dashboard with privacy boundary; activity; notifications | Balances | Blocked-admin-path tests | Met Dec 2 (freeze Dec 2) |
| It10 | Nov 30 to Dec 4 | Hardening | Full test pass; security and ADA checks; rate limiting; load check; User Guide | Freeze | Test Reports 2.5 | Met Dec 6; manual accessibility and laptop load checks Dec 7; usability sessions 2 to 5 open |
| Delivery | Dec 7 and Dec 11 | Final delivery | Documents and source files Dec 7; presentation on Zoom with a recorded demo Dec 11 | It10 | Submission | Planned |

---

# 3 Backlog and work breakdown

## 3.1 Prioritized backlog summary

Priority: Must, Should, Could, as in the Requirements. Status is the repository at `c4bbcd2`.

| Rank | Backlog item | Use cases and requirements | Priority | Estimate | Iteration | Status |
|---|---|---|---|---|---|---|
| 1 | Accounts, sessions, profile | UC-ACC-01 to UC-ACC-03, UC-GST-01; FR-ACC-01 to FR-ACC-18 | Must | 106 h (It0 to It2) | It1, It2 | Done |
| 2 | Groups, invitations, members | UC-GRP-01, UC-GRP-02; FR-GRP-01 to FR-GRP-12, FR-GRP-16 | Must | 69 h (with 3) | It3 | Done |
| 3 | Events | UC-GRP-03; FR-GRP-13 to FR-GRP-15 | Must | in 2 | It3, It7 | Done (event tag It7) |
| 4 | Manual expense, splits, autosplit | UC-EXP-01, UC-EXP-07; FR-EXP-01 to FR-EXP-05, FR-SPL-03 to FR-SPL-10 | Must | 87 h (with 5) | It4 | Done |
| 5 | Balances | FR-SPL-11, FR-SPL-12 | Must | in 4 | It4 | Done |
| 6 | Prototype demo | none | n/a | 34 h | It5 | Done |
| 7 | Receipt upload and AI reading | UC-EXP-04; FR-EXP-10 to FR-EXP-17 | Must | 80 h (with 8) | It6 | Done with the fallback reader |
| 8 | Edit and delete expense | UC-EXP-05; FR-EXP-32 | Must | in 7 | It6, It7 | Done; creator-edit rule Dec 6 |
| 9 | Review and assign items | UC-EXP-02; FR-EXP-20 to FR-EXP-26 | Must | 70 h (with 10, 11) | It7 | Done |
| 10 | Settle debt | UC-SET-01; FR-SPL-13 to FR-SPL-17 | Must | in 9 | It7 | Done |
| 11 | Delete picture, keep items; 7-day cleanup | UC-EXP-03; FR-EXP-30, FR-EXP-31, FR-EXP-33, FR-EXP-34 | Should | in 9 | It7, It10 | Done (job run by hand, Q-009) |
| 12 | Budgets and goals | UC-BUD-01; FR-BUD-01 to FR-BUD-06 | Must | 70 h (with 13, 14) | It8 | Done |
| 13 | Monthly analysis | UC-ANL-01; FR-ANL-01 to FR-ANL-05 | Must | in 12 | It8 | Done |
| 14 | Recurring bills | UC-EXP-06; FR-EXP-06, FR-SPL-01 | Should | in 12 | It8 | Done |
| 15 | Admin dashboard, activity | UC-ADM-01, UC-SOC-01; FR-ADM-01 to FR-ADM-07, FR-SOC-01 | Must | 36 h (with 16) | It9 | Done |
| 16 | Notifications | UC-SOC-02; FR-SOC-02 | Should | in 15 | It9 | Done |
| 17 | Grant and revoke admins | UC-ADM-02; FR-ADM-08 | Should | in 18 | It10 | Done (API) |
| 18 | Security, rate limiting, load check, accessibility | NFR-SEC-01 to NFR-SEC-08, NFR-PER-01, NFR-A11Y-01 to NFR-A11Y-04 | Must | 62 h (with 19) | It10 | Done except manual accessibility pass |
| 19 | Documents, test report, user guide | NFR-QUA-01, NFR-QUA-02 | Must | in 18 | It3 to It10 | Done Dec 6 |
| 20 | Final presentation and source package | M8 | Must | 12 h | Delivery | Planned |
| 21 | Standalone split creation (old UC-03) | FR-SPL-02 | Must | n/a | n/a | Closed: merged into UC-EXP-01 and UC-EXP-06 (CHG-003) |
| 22 | Password reset | FR-ACC-11 | Should (stretch) | n/a | n/a | Deferred (Q-011) |
| 23 | Comments, reactions, advice | FR-SOC-03, FR-ANL-06 | Could | n/a | n/a | Cut at the Dec 2 freeze (CHG-012) |
| 24 | Local Qwen reader adapter | INT-004 | Should | n/a | Dec 7 | Runs on the demo laptop; commit due Dec 7 (CHG-017) |

## 3.2 Work breakdown structure

```
1 Shared Expense Management Tool
├── 1.1 Project management
│   ├── 1.1.1 Charter, plan, effort estimation
│   ├── 1.1.2 Iteration planning, close-outs, retrospectives
│   └── 1.1.3 Risk, issue and change tracking
├── 1.2 Accounts and access
├── 1.3 Groups and events
├── 1.4 Expenses and splits
│   ├── 1.4.1 Manual expense
│   ├── 1.4.2 Split engine (even, custom, percentage, autosplit)
│   └── 1.4.3 Balances and settlement
├── 1.5 Receipt capture
│   ├── 1.5.1 Upload and storage
│   ├── 1.5.2 Reader process (JSON, retry)
│   └── 1.5.3 Review, assignment, picture deletion
├── 1.6 Budgets, analysis, recurring bills
├── 1.7 Administration, activity, notifications
├── 1.8 Frontend and design (React screens, Figma, mockups)
├── 1.9 Testing and quality
│   ├── 1.9.1 Unit and API tests (pytest, Vitest)
│   ├── 1.9.2 Receipt test set and accuracy run
│   └── 1.9.3 Security, accessibility, load checks
└── 1.10 Documentation and delivery
    ├── 1.10.1 Seven required documents
    └── 1.10.2 Final presentation and source files
```

## 3.3 Work package details

Effort is in person-hours; It3 to It5 come from the Iteration Plan, It6 to It10 were estimated at each kickoff (Team Effort Estimation section 4). Duration is calendar time. Every package is complete at `c4bbcd2` except 1.10.2.

| WBS ID | Work package | Owner | Output and completion test | Effort (Cole / Mick / Lukas / Xander = total) | Duration | Predecessor |
|---|---|---|---|---|---|---|
| 1.2 | Accounts, sessions, profile | Lukas; Cole, Mick | Register, login, sessions, profile; `test_auth`, `test_profile` pass | 30 / 19 / 36 / 21 = 106 (It0 to It2) | 3 weeks | ERD |
| 1.3 | Groups and events | Lukas; Cole, Mick, Xander | Group, invite, remove, event; group tests pass | 21 / 7 / 25 / 16 = 69 | 1 week | 1.2 |
| 1.4 | Expenses, splits, balances | Lukas; Cole, Mick, Xander | Three split methods, balances; split and integration tests pass | 24 / 13 / 27 / 23 = 87 | 1 week | 1.3 |
| 1.8 | Prototype demo | Team | Demo Oct 30 | 11 / 5 / 9 / 9 = 34 | 1 week | 1.4 |
| 1.5.1, 1.5.2 | Receipt tables, upload, reader, upload screens, test set | Cole; Mick, Lukas, Xander | Upload checks and reader tests pass | 24 / 12 / 24 / 20 = 80 | 1 week planned; 3 weeks actual | 1.4 |
| 1.5.3, 1.4.3 | Review and assign, settle, edit and delete, picture deletion | Lukas; Cole, Mick, Xander | Confirmation, settlement and consistency tests pass | 24 / 10 / 22 / 14 = 70 | 1 week planned; 2 weeks actual | 1.5.1 |
| 1.6 | Budgets, analysis, recurring bills | Lukas; Mick, Cole, Xander | Budget, analysis, recurring tests pass | 22 / 12 / 22 / 14 = 70 | 1 week planned; 3 weeks actual | 1.4 |
| 1.7 | Admin, activity, notifications | Lukas; Mick, Cole, Xander | Admin boundary, activity, notification tests pass | 10 / 6 / 12 / 8 = 36 | 3 days planned; 1.5 weeks actual | 1.4.3 |
| 1.9, 1.10.1 | Hardening, documents | Team | Suites green, rate limit, load check, documents approved | 14 / 12 / 14 / 22 = 62 | 1 week | Freeze |
| 1.10.2 | Final presentation and source package | Xander; Mick | Recorded demo of every Must use case for the Dec 11 Zoom presentation; repository runs from README | 3 / 3 / 3 / 3 = 12 | Dec 11 | 1.9 |

---

# 4 Estimation and capacity

## 4.1 Estimation method and assumptions

Relative sizing (S, M, L, XL) to rank the backlog, then ideal person-hours per story at kickoff. Estimates include coding, review, testing, integration and documentation. Stories are small enough to finish in one to three days; a story without an estimate cannot enter a sprint (Definition of Ready). Planned hours were compared with what the team actually spent at the end of the course (section 4.4). Jira holds no logged time, so actual hours are each member's self-reported weekly average; the method is in the [Team Effort Estimation](teameffortestimation.md) section 3.

## 4.2 Effort and duration

| Task | Effort estimate | Duration estimate | Reason for difference | Confidence |
|---|---|---|---|---|
| It3 groups and events | 69 person-hours | 5 days | Four people in parallel; backend waits on migrations | High (met) |
| It4 expenses, splits, balances | 87 person-hours | 5 days | Heaviest week; Figma prototype in parallel | High (met, merged 2 days late) |
| It6 receipt upload and reader | 80 person-hours | 5 days | Reader vendor choice and migration fixes came first | Low (took 3 weeks) |
| It7 review, settle | 70 person-hours | 5 days | Shared item-assignment contract across three owners | Medium (took 2 weeks) |
| It8 budgets, analysis, recurring | 70 person-hours | 5 days | Overlapped with It7 leftovers and Thanksgiving | Low (took 3 weeks) |
| It9 admin, activity | 36 person-hours | 3 days | Holiday week | Medium (landed Dec 2) |
| It10 hardening | 62 person-hours | 5 days | Audits and documents in one week | Medium (landed Dec 6) |
| Sponsor review of the demo | 1 person-hour | 7 calendar days | Waiting for written feedback | High |

## 4.3 Team capacity

Hours below are each member's reported average for a normal week this semester, given to the document owner on Dec 6 and 7. Reported hours are hours actually worked, so the focus factor is already applied. Iterations are one week, so usable sprint capacity equals usable weekly hours. Thanksgiving week (It9) has three working days and is planned at 60%. No member reported other planned absences.

| Team member | Role | Hours available per week | Planned absence | Focus factor | Usable sprint capacity | It9 capacity | Backup |
|---|---|---|---|---|---|---|---|
| Colton "Cole" Hanson | Frontend and reader lead | 12 to 13 | Thanksgiving Nov 26 to 27 | Included (reported worked hours) | 12 to 13 h | 7 to 8 h | Xander (UI fixes) |
| Xander McKie | Testing and documentation lead | 10 to 12 | Thanksgiving Nov 26 to 27 | Included | 10 to 12 h | 6 to 7 h | Cole (document review) |
| Lukas Viskovic | Backend lead | 6 to 8 | Thanksgiving Nov 26 to 27 | Included | 6 to 8 h | 4 to 5 h | Mick |
| Mick Leinbach | Database lead | 2 to 3 | Thanksgiving Nov 26 to 27 | Included | 2 to 3 h | 1 to 2 h | Lukas |
| **Team** | | **30 to 36** | | | **30 to 36 h per sprint** | **18 to 22 h** | |

**Estimated effort for Iterations 6 to 10 against capacity** (person-hours; capacity from the table above):

| Iteration | Cole est. / cap. | Mick est. / cap. | Lukas est. / cap. | Xander est. / cap. | Team est. | Team capacity |
|---|---|---|---|---|---|---|
| It6 | 24 / 12 to 13 | 12 / 2 to 3 | 24 / 6 to 8 | 20 / 10 to 12 | 80 | 30 to 36 |
| It7 | 24 / 12 to 13 | 10 / 2 to 3 | 22 / 6 to 8 | 14 / 10 to 12 | 70 | 30 to 36 |
| It8 | 22 / 12 to 13 | 12 / 2 to 3 | 22 / 6 to 8 | 14 / 10 to 12 | 70 | 30 to 36 |
| It9 | 10 / 7 to 8 | 6 / 1 to 2 | 12 / 4 to 5 | 8 / 6 to 7 | 36 | 18 to 22 |
| It10 | 14 / 12 to 13 | 12 / 2 to 3 | 14 / 6 to 8 | 22 / 10 to 12 | 62 | 30 to 36 |
| **It6 to It10** | **94 / 55 to 60** | **52 / 9 to 14** | **94 / 28 to 37** | **78 / 46 to 55** | **318** | **138 to 166** |

## 4.4 Planned versus actual

Actual hours are the reported weekly average times 11 one-week iterations (It0 to It10, Sep 21 to Dec 6). They are self-reported, not a timesheet. Planned totals include the 3 hours each for Dec 7.

| Member | Planned total | Actual total (reported average × 11) | Actual as share of plan | Planned per week | Actual per week |
|---|---|---|---|---|---|
| Cole | 183 | 132 to 143 | 72% to 78% | 16.6 | 12 to 13 |
| Xander | 150 (plus document hours outside the plan) | 110 to 132 | 73% to 88% | 13.6 | 10 to 12 |
| Lukas | 194 | 66 to 88 | 34% to 45% | 17.6 | 6 to 8 |
| Mick | 99 | 22 to 33 | 22% to 33% | 9.0 | 2 to 3 |
| **Team** | **626** | **330 to 396** | **53% to 63%** | **56.9** | **30 to 36** |

**What the comparison shows.** The plan assumed about 57 hours a week from the team and the four members worked 30 to 36. That gap, together with work that crossed owners (the reader, receipt tables and routes, the Sprint 8 backend), is the main reason features planned for It6 to It9 landed one to three weeks late (section 2.1). The task estimates were also high: from Nov 2 to Dec 6 the team reported 150 to 180 hours against 318 planned for It6 to It10, and every Must still landed. Every Must still landed, after Could items were cut. The largest gap is on the backend (34% to 45% of plan), which matches the backend pieces of It8 and It9 landing between Nov 29 and Dec 4. For any further sprint, estimates use the measured capacity: about 33 hours a week for the team (30 to 36), with no member planned above their own reported average and task estimates scaled by 0.6 (Team Effort Estimation section 6).

---

# 5 Schedule and dependencies

## 5.1 Task dependencies

| From task | To task | Dependency type | Explanation | Risk if delayed | Result |
|---|---|---|---|---|---|
| ERD and migrations (It0) | Every feature | Finish to start | All records live in the schema | Everything slips | Met |
| Auth and sessions (It1, It2) | Groups and later features | Finish to start | Every record belongs to a signed-in user | Groups slip | Met |
| Groups and membership (It3) | Expenses (It4) | Finish to start | An expense belongs to a group | Ledger slips | Met |
| Split engine and balances (It4) | Receipt confirm, settle (It7); analysis (It8) | Finish to start | Downstream features read or write balances | Receipts and analysis slip | Met |
| Reader choice (OI-03) | Reader process (It6) | Finish to start | Cannot build without a model and key | Receipts slip | Met Nov 21 (late) |
| Extracted JSON contract | Review screen (It7) | Finish to start | Storage and review must agree | Rework | Met; Sprint 8 integration contract |
| Receipt migrations (Mick, Lukas branches) | Merge to `main` | Finish to finish | Two heads broke `alembic upgrade` | Broken setup | Met Dec 4 (`f86a0b3c25d7`) |
| UI implementation | UI test preparation | Start to start | Tests start when screens start | Late coverage | Met |
| Feature freeze (Dec 2) | Hardening (It10) | Finish to start | No new features once audits begin | Unstable demo | Met |
| Hosting decision | Demo setup | Finish to start | Where the demo runs | No demo | Met Dec 6 (local laptop, ADR-16) |

## 5.2 Schedule

The Gantt chart shows planned bars and, where the work landed later, the actual finish as a milestone.

```mermaid
gantt
    title Shared Expense Management Tool, Sep 23 to Dec 7, 2026 (status Dec 6)
    dateFormat  YYYY-MM-DD
    axisFormat  %b %d
    section Foundation
    It0 warm-up                         :done, i0, 2026-09-23, 3d
    It1 auth foundation                 :done, i1, 2026-09-28, 5d
    It2 sessions and profile            :done, i2, 2026-10-05, 5d
    section Core ledger
    It3 groups and events               :done, i3, 2026-10-12, 5d
    It4 expenses, splits, balances      :done, i4, 2026-10-19, 5d
    It5 prototype demo                  :done, i5, 2026-10-26, 5d
    section Receipts and money
    It6 receipt upload and reader       :done, i6, 2026-11-02, 5d
    Reader landed                       :milestone, 2026-11-21, 0d
    It7 review, assign, settle          :done, i7, 2026-11-09, 5d
    It7 merged on main                  :milestone, 2026-11-24, 0d
    section Insight and admin
    It8 budgets, analysis, recurring    :done, i8, 2026-11-16, 5d
    It9 admin, activity (3 days)        :done, i9, 2026-11-23, 3d
    Feature freeze                      :milestone, 2026-12-02, 0d
    It8 and It9 complete on main        :milestone, 2026-12-06, 0d
    section Finish
    It10 hardening and documents        :done, i10, 2026-11-30, 5d
    Documents approved                  :milestone, 2026-12-06, 0d
    Final delivery                      :crit, milestone, 2026-12-07, 0d
```

## 5.3 Critical work and float

The critical path was **ERD → auth → groups → expenses, splits, balances → receipt upload and reader → review and assign → feature freeze → hardening → delivery.** The reader carried the most uncertainty and consumed the float: It6 finished three weeks after plan. The response was to keep the manual-entry path working end to end so the ledger never waited on the reader, and to cut Could items. Items with float (notifications, recurring bills, grant and revoke) were built after their Must neighbours.

| Critical task or path | Deadline controlled | Available slack | Early warning | Response |
|---|---|---|---|---|
| Reader process | M5, M8 | None after Nov 13 | Receipts stuck at `uploaded` on Nov 16 | Temporary Haiku reader Nov 21; manual entry kept |
| Sprint 8 backend (budgets, analysis, admin) | M6 freeze | 1 week | Backend not merged by Nov 27 | One integration push Dec 3 to 4; frontend in parallel against mocks |
| Demo-laptop setup | M8 | 1 day | Any setup error on Dec 6 | Backup laptop and seed rebuild (Architecture 9.3) |

## 5.4 Resource balancing

Xander carried testing, documentation and Figma together (R-10). Iterations 3 and 4 were the heaviest planned weeks. Cole built from the Figma style page when Figma lagged; each owner wrote the tests for their own code. The backend had the largest gap between plan and capacity (section 4.4); in It8 to It10 Mick took the analysis queries and admin tables, Cole built frontend against mocked responses, and Xander built the activity and admin pages from his mockups (SCRUM-154) so the backend owner could focus on routes.

---

# 6 Sprint operating plan

## 6.1 Sprint cadence

| Event | Purpose | Participants | Timing and timebox | Output |
|---|---|---|---|---|
| Iteration kickoff | Pick stories, confirm estimates and owners, agree request and response shapes | Whole team | Monday, 30 minutes | Sprint goal and backlog in Jira |
| Stand-up | Progress and blockers | Whole team | Start of each class, 10 minutes | Updated board |
| Friday close-out | Demo what is done; run the full regression; move unfinished stories back | Whole team | Friday, 45 minutes | Review result and next candidate backlog |
| Retrospective | One thing to keep, one to change | Whole team | Friday after close-out, 20 minutes | One or two improvement actions |

## 6.2 Sprint plan: final delivery (Dec 7)

| Sprint field | Team entry |
|---|---|
| Sprint number and dates | Delivery, Sunday Dec 6 to Monday Dec 7, 2026 |
| Sprint goal | Present and demo every Must use case live from the presenter laptop. |
| Committed stories or deliverables | SCRUM-163 presentation; SCRUM-160 source package; NFR-PER-01 repeat on the laptop; NFR-PER-02 accuracy run; NFR-USE-01 usability test; Q-009 cleanup run |
| Capacity and known absences | 3 hours each planned; no absences |
| Main dependencies | Laptop with Docker, Python 3.12, Node 22 and a GPU for Qwen; a local certificate the demo devices trust; reader API key and internet only for the Haiku fallback |
| Review evidence | Live demo; Test Reports section 2.5; approved documents |
| Plan adjustment rule | If the Qwen reader fails live, start the Haiku fallback, then the failed-read screen and manual entry; if the laptop fails, switch to the backup laptop. Code is due Dec 7: the Qwen adapter (CHG-017) and the Dec 7 accessibility and dependency fixes. After that, only fixes found while recording the video, each with the full suites run before it is re-recorded. |

## 6.3 Definition of Ready and Definition of Done

| Definition | Required conditions |
|---|---|
| Team Ready definition | The story names its use case flow and FR IDs; it has an owner and an hour estimate; its acceptance criteria are written as Given/When/Then or concise checks; dependencies (migration, contract) are merged or mocked; it fits in one iteration. |
| Team Done definition | Acceptance criteria pass; an automated test that can fail is merged with the code; the pull request is reviewed by someone other than the author; backend, reader and frontend suites pass; the README still runs; documentation and traceability are updated; the increment can be demonstrated. |

---

# 7 Roles and responsibilities

| Role or person | Main responsibilities | Decision authority | Backup | Expected evidence |
|---|---|---|---|---|
| Colton "Cole" Hanson, frontend and reader lead | React screens, design system, upload and review UI, reader process, accessibility fixes | Frontend design; reader model (ADR-12) | Xander | Merged screens, frontend tests, reader tests |
| Mick Leinbach, database lead | Schema, migrations, seed data, data rules, analysis queries, scripts, source package | Table design with team agreement | Lukas | Migrations, seeds, single-head test |
| Lukas Viskovic, backend lead | FastAPI routes, auth, validation, split and balance logic, settlements, budgets, admin, security fixes | API design | Mick | Routes, backend tests, security checklist |
| Xander McKie, testing and documentation lead; scrum master; document owner | Tests, regression runs, test report, all seven documents, Figma and mockups, Jira, demo script, activity and admin pages | Document format, test scope, plan updates within approved scope | Cole | Current documents, test report, decision log |
| Instructor | Grades and gives feedback | Final approval | n/a | Graded feedback |
| Sponsor (Commerce Bank mentors) | Feedback at demos | Scope agreement | n/a | Written feedback |

Everyone writes tests for their own code, reviews at least one teammate's pull request each iteration, and keeps Jira current.

---

# 8 Communication plan

| Information | Creator or source | Audience | Method or location | Frequency or trigger | Owner |
|---|---|---|---|---|---|
| Day-to-day questions and async stand-ups | Team | Team | Team chat | Daily | All |
| Sprint status | Jira board and close-out | Team, instructor | Status report (section 12.1) and demo | End of each iteration | Xander |
| Technical decision | Team discussion | Developers and testers | Architecture ADRs, Requirements change table | When a significant decision occurs | Xander records; owner confirms |
| Code and documents | Pull requests | Team | GitHub | Continuous | All |
| Planning, review, retrospective | Team | Team | Zoom or in person | Weekly | Xander schedules |
| Demo feedback | Sponsor | Team | Written feedback, saved in the course project folder | After each demo | Xander |

## 8.1 Team communication rules

- Say it early: a blocker raised the same day costs hours; one raised on Friday costs the sprint.
- Expected response time in the team chat: the same day on weekdays.
- No one merges their own pull request.
- Changes to a table or endpoint are announced before merging.
- Decisions are written down (Requirements change table or Architecture ADRs), not left in chat.
- If you cannot make a deadline, tell the team 24 hours ahead.
- In Zoom demos one person shares the screen; everyone else is muted unless speaking.
- Escalation: unresolved blocker for two days goes to the stand-up, then to the instructor.

---

# 9 Quality plan

| Quality activity | When it occurs | Owner | Entry condition | Completion evidence |
|---|---|---|---|---|
| Code review | Before every merge | Peer reviewer | Suites pass locally | Approved pull request |
| Unit and API tests (pytest, Vitest; CHG-010) | During implementation | Story owner | Testable behavior identified | Passing tests; 376 + 686 + 40 at `c4bbcd2` |
| Regression | Each Friday close-out and before delivery | Xander | Features merged | Test Reports run entries |
| Receipt reading accuracy | Before the demo | Xander, Cole | Reader connected | NFR-PER-02 result, 15-receipt set |
| Security checklist | It10 | Lukas, Xander | Freeze | Architecture 13.1 evidence column |
| Accessibility | Each screen; full pass It10 | Cole, Xander | Screen built | axe scan; keyboard and screen-reader pass |
| Load check | It10 and on the demo laptop | Mick, Xander | Seeded database | NFR-PER-01 result |
| Usability | Before the demo | Xander | Build frozen | 4 of 5 first-time users add an expense within 3 minutes (NFR-USE-01) |
| Data | Before each demo | Mick | Docker running | `seed_monthly_report.py --refresh` succeeds |

## 9.1 Defect handling

1. Whoever finds a bug files it in Jira (or the Test Reports incident list) with steps, expected and actual results, and a severity: Blocker (no demo or data loss), Major (a Must flow fails), Minor (cosmetic or a workaround exists).
2. Xander triages within one working day.
3. Blockers stop new work until fixed. Majors are fixed before the sprint review. Minors go to the backlog.
4. The fixer adds a test that fails without the fix.
5. Xander re-tests and closes the incident. Unresolved defects at delivery are listed in the Test Reports with their workaround.

---

# 10 Risks and issues

## 10.1 Risk register

Probability and impact: L, M, H. R-1 to R-7 are the Charter risks; R-8 to R-16 come from the Oct 15 and Oct 29 plans; R-17 and R-18 are new on Dec 6.

| Risk ID | Possible problem | Probability | Impact | Trigger | Mitigation and contingency | Owner | Status |
|---|---|---|---|---|---|---|---|
| R-1 | The model misreads receipts | M | M | Accuracy below 90% on the test set | Mandatory review (Obj-3); one retry; manual entry; accuracy run before demo | Cole | Mitigated Dec 7: Cole's tuned Qwen run 95.7% (about 47% untuned). Open until the adapter is in the app and re-measured |
| R-2 | Scope creep | M | H | New feature requested mid-sprint | Swap rule; Could then Should cut first | Xander | Closed at the Dec 2 freeze |
| R-3 | Admin privacy rule ambiguous | L | M | New admin figure requested | Four counts only (Requirements Q-001) | Lukas | Closed Dec 6 |
| R-4 | Open questions block work | L | M | Story waits on a decision | Every question owned and dated (Requirements 1.5) | Xander | Closed Dec 6 |
| R-5 | Accessibility deferred too late | M | M | No manual pass by Dec 6 | Labels and alerts built in; axe scan; Dec 6 fixes in the code (`34f4cea`) | Cole | Closed Dec 7 (keyboard and screen-reader pass) |
| R-6 | Team availability in exam weeks | M | M | Missed stand-ups | Reduced-capacity planning; backups | Team | Open until Dec 7 |
| R-7 | Sponsor pushes toward real bank integration | L | H | Venmo or bank request | Out-of-scope list; "records outside payment" wording | Xander | Closed (Venmo answered as out of scope) |
| R-8 | Charter delivery Dec 2 versus plan Dec 7 | n/a | H | Two dates in two documents | Confirmed Dec 7; Charter m8 updated (CHG-007) | Xander | Closed Dec 6 |
| R-9 | It9 holds admin, activity and polish in Thanksgiving week | M | M | Not merged by Nov 27 | Activity and admin landed Dec 2 | Team | Closed Dec 2 |
| R-10 | Xander carries Figma, tests and documents | M | M | Documents behind | Owners write their own tests; Cole builds from the style page | Xander | Closed (documents approved Dec 6) |
| R-11 | It10 holds every audit, the load check and the User Guide | M | M | Checks not run by Dec 4 | Incremental checks; load check Dec 6 | Team | Closed Dec 7 |
| R-12 | Reader tool and key not final at It6 start | H | M | Receipts stay `uploaded` | Haiku fallback Nov 21; Qwen target decided Dec 6 (ADR-12) | Cole | Closed |
| R-13 | Must items not placed in an iteration (edit and delete, standalone split, saved ratio) | M | M | Unscheduled Must | Edit and delete It7; saved ratio It6; standalone split merged (CHG-003) | Xander | Closed |
| R-14 | One owner per component, so an absence stalls it | M | M | Owner unavailable | Mandatory cross-review | Team | Open until Dec 7 |
| R-15 | `GET /users` exposed emails; server password rule thought length-only | H | H | Probe Oct 30 | Route removed; server rule tested | Lukas | Closed Dec 2 |
| R-16 | Event data model differs from the agreed design | M | M | Event expense needed | Optional `event_id` on expenses (ADR-05) | Mick | Closed (It7) |
| R-17 | The Haiku fallback needs internet and an API key | L | M | No network in the room | Qwen runs offline on the laptop; manual-entry path; seeded confirmed receipts; backup laptop | Cole | Mitigated Dec 7 |
| R-18 | Mick's hours not reported, weakening participation evidence | M | M | No figure by Dec 7 | Ask Mick for his weekly average; Jira assignments as secondary evidence | Xander | Closed Dec 7 (2 to 3 hours a week) |
| R-19 | The Qwen adapter is committed Dec 7, just before the demo video | M | H | Reader tests or a live receipt fail on the laptop | Reader tests and one live receipt before recording; Haiku fallback ready | Cole | Open |
| R-20 | A demo device does not trust the laptop's certificate | L | M | Browser certificate warning | Install the local certificate authority on the demo devices beforehand; use the laptop's own browser | Xander | Open |

## 10.2 Issue log

| Issue ID | Current problem | Effect | Action | Owner | Due date | Status |
|---|---|---|---|---|---|---|
| I-1 | Reader vendor not confirmed (OI-03) | Receipts not read | Haiku fallback Nov 21; Qwen target decided (ADR-12) | Cole | Dec 6 | Closed Dec 6 |
| I-2 | Tests use pytest and Vitest; Charter named unittest (OI-26) | Mismatch with the Charter | Exception recorded (CHG-010, ADR-04); Charter note added | Xander | Dec 6 | Closed |
| I-3 | `GET /users` had no authentication | Email leak | Route removed; `test_users_endpoint_is_removed` | Lukas | Dec 2 | Closed |
| I-4 | Password rule only in the browser | Weak passwords via API | Server rule and tests | Lukas | Nov 6 | Closed |
| I-5 | No `GET /groups`; group list in browser storage | Wrong list on a second device | `GET /groups` used by the frontend | Lukas, Cole | Nov 24 | Closed |
| I-6 | Decisions on OI-05, OI-07, OI-19, OI-20 not recorded | Unclear behavior | Recorded as the implemented behavior in Requirements v2.0 (FR-GRP-11, FR-GRP-14, FR-SPL-09, FR-EXP-02) | Xander | Dec 6 | Closed |
| I-7 | When are never-confirmed pictures deleted? | Privacy | 7 days, then `abandoned` (BR-RCP-01); job built | Mick | Dec 4 | Closed (scheduling is Q-009) |
| I-8 | Duplicate Jira tickets (SCRUM-45/60, SCRUM-50/59) | Double counting | The Jira export no longer contains SCRUM-45 to SCRUM-60 | Xander | Nov 16 | Closed |
| I-9 | Seed used placeholder password hashes | Seeded logins fail | `seed_monthly_report.py` logins verified Dec 6 (load check logged in all 7 accounts) | Mick, Xander | Dec 6 | Closed |
| I-10 | Cleanup and recurring jobs have no scheduler on the laptop | Old pictures linger; bills not added | Run both scripts by hand before recording (Q-009) | Mick | Dec 7 | Mitigated Dec 7: Mick ran the cleanup by hand |
| I-11 | Accuracy run, usability test and manual screen-reader pass not done | NFR-PER-02, NFR-USE-01, NFR-A11Y-04 unverified | Run before the demo where possible; otherwise report as open in the Test Reports | Xander, Cole | Dec 7 | Partly closed Dec 7: screen-reader and keyboard pass done; accuracy met on Cole's Qwen run outside the app; usability 1 of 5 sessions, the rest in a separate usability document |
| I-12 | Mick's weekly hours not reported | Effort document incomplete | Figure received: 2 to 3 hours a week; effort document and capacity updated | Xander | Dec 7 | Closed Dec 7 |

---

# 11 Change and configuration control

## 11.1 Scope and plan change process

| Step | Team procedure |
|---|---|
| 1 Request | Anyone records the change, reason, requester and date in the team chat or as a Jira ticket. |
| 2 Analyze | Xander and the affected owner estimate value, effort, schedule, risk, quality and document effects. Adding something removes something of equal size. |
| 3 Decide | Routine changes inside approved scope: the owner and Xander. Changes to a Must requirement, the Charter scope or the delivery date: the whole team, with the instructor told; scope boundary changes also go to the sponsor. |
| 4 Update | Revise the backlog, Requirements change table (CHG-xxx), this plan, Architecture ADRs and tests as needed. |
| 5 Communicate | Tell affected stakeholders what changed and why at the next stand-up or by message. |

## 11.2 Configuration management

| Item | Rule |
|---|---|
| Repository | One GitHub repository, `Colton-Hanson/LCMX-Inc.` (note the trailing period). `main` always runs. |
| Branches and pull requests | Work on a feature branch; merge by reviewed pull request. |
| Commit messages | Short; say what and why; reference the Jira ticket where there is one. |
| Schema | Every change is an Alembic migration; one head enforced by a test. |
| Secrets | Never committed; `.env` files git-ignored; placeholders in `.env.example`. |
| Baselines and releases | Each document states the commit it describes. Release 1.0 is `c4bbcd2` plus any document-only commits; it is tagged for the final demo. |
| Documents | Markdown in the repository; version number and revision history updated on each change. |

---

# 12 Progress tracking

| Measure | How calculated or judged | Source | Frequency | Decision it supports |
|---|---|---|---|---|
| Sprint goal result | Met, partly met or not met, with the reason | Close-out | Each iteration | Adjust scope or process |
| Planned versus actual hours | Estimates against reported hours (section 4.4) | Effort document | Each iteration; final Dec 6 | Size the next sprint at measured capacity |
| Forecast | Remaining Must work against measured capacity | Backlog | Each iteration | Move or split work |
| Test and defect status | Suites green; open Blocker and Major incidents | Test Reports, Jira | At least weekly | Release readiness |
| Milestone status | Section 2.1 | This plan | Each iteration | Escalate slips |

## 12.1 Status report format

Posted in the team chat and kept with the Test Reports after each close-out:

```
Iteration N status, week of <date>
Goal: <one sentence>              Result: Met / Partly met / Not met
Done: <stories and what a user can now do>
Not done: <stories, why, where they moved>
Planned vs reported hours: <x / y>
Tests: backend <n>, frontend <n>, reader <n>; open Blocker / Major / Minor
Risks changed: <ID and what changed>
Decisions made: <CHG or ADR IDs>
Next goal: <one sentence>
Help needed: <list>
```

**Latest report (Dec 6):** Goal: harden and document release 1.0. Result: Met except manual accessibility and usability checks. Done: rate limiting, route-authentication test, 7-day cleanup job, recurring bills, budgets, monthly report, notifications, creator-edit rule, profile photo, all documents approved. Tests: backend 376, frontend 686, reader 40, all passing; no open Blocker or Major. Risks changed: R-8, R-3, R-4, R-12 closed; R-17, R-18 added. Decisions: CHG-005 to CHG-009, CHG-013, CHG-014; ADR-12 to ADR-16. Next goal: deliver Dec 7. Help needed: none (Mick's hours received Dec 7).

**Update (Dec 7):** merged `34f4cea` (dialog inert, focus rings, report title wrap). Keyboard and screen-reader pass done. Load check with 4 devices on the demo laptop passed (CHG-015). Cole's tuned Qwen run reached 95.7% outside the app. Usability: 1 of 5 sessions, under 3 minutes, unaided. Still open: usability sessions 2 to 5, the in-app accuracy run, and the Q-009 cleanup run. HTTPS works on the demo laptop with a local certificate and `COOKIE_SECURE=true` (CHG-016). The live demo uses the Qwen reader; Cole commits its adapter Dec 7 (CHG-017). Later on Dec 7: the final presentation is confirmed for Dec 11 on Zoom with a recorded demo (CHG-018); Mick ran the picture cleanup; an axe scan of every screen and a 390 px check passed after two label fixes; npm and pip audits are clean after dependency bumps; the User Guide screenshots were retaken.

---

# 13 Tools and environments

| Purpose | Tool or environment | Location | Access owner | Use and backup notes |
|---|---|---|---|---|
| Source control | GitHub | <https://github.com/Colton-Hanson/LCMX-Inc.> | Cole (repository owner) | Feature branches and pull requests; every member has a full clone |
| Project board | Jira, SCRUM project | Team Jira site | Xander | To Do, In Progress, Done; requirement IDs on stories; exported to `Jira.csv` |
| Development | Local stack: Docker Postgres, Uvicorn :8000, Vite :5173 | README | Each developer | `.env` per developer |
| Test | pytest database `shared_expense_sprint4_test`; Vitest; reader fake client | Test Plan section 11 | Xander | Re-created by migrations |
| Demo | Presenter laptop; backup laptop | Architecture section 9 | Xander, Cole | Seed rebuild and `pg_dump` backup |
| Design | Figma and HTML mockups | Linked from the README | Xander, Cole | View-only link |
| Reader model | Local Qwen3.5-2B with RapidOCR (demo); Anthropic API (fallback) | Qwen adapter (commit due Dec 7); `temporary-reader/` | Cole | Fallback key in `temporary-reader/.env` only |
| Meetings | Zoom and in person | n/a | Xander | Test screen share before each demo |

---

# 14 Review and submission

## 14.1 Review decisions

| Reviewer | Role | Decision | Conditions or comments | Date |
|---|---|---|---|---|
| Xander McKie | Student reviewer and project lead | Approve | Requested changes from the instructor's feedback applied in v2.0: capacity filled from every member's reported hours, dates reconciled to Dec 7, statuses synchronized to `c4bbcd2`, resolved issues closed | Dec 6, 2026 |
| Cole Hanson, Mick Leinbach, Lukas Viskovic | Team members | Approve | Approved the Requirements v2.0 and Architecture v2.0 this plan depends on | Dec 6, 2026 |
| Commerce Bank mentors | Project sponsor | Pending | Final presentation | Dec 11, 2026 |
| Shah, Syed Jawad Hussain | Instructor | Pending | Final submission | Dec 7, 2026 |

## 14.2 Final submission checklist

- [x] The plan agrees with the Charter (m8 now Dec 7), Requirements v2.0, Architecture v2.0 and the course calendar.
- [x] Mandatory work and the MVP appear before optional or stretch work.
- [x] Every sprint has a clear goal, a demonstrable outcome and a recorded result.
- [x] The WBS reaches schedulable work packages with owners, completion tests and effort.
- [x] Effort, duration, dependencies, capacity and planned absences are filled in from every member's reported figures.
- [x] Testing, integration, documentation, reviews and defect work appear in the plan.
- [x] Communication, risk, change, configuration and progress practices are clear.
- [x] The plan records what changed after the latest review (revision 2.0, section 12.1).
- [x] All template prompts and unused example rows have been removed.
- [x] Team name confirmed (LCMX Inc.); version, date, author list and approval decisions are current.
