# Team Effort Estimation: Shared Expense Management Tool

*CS451R Agile Software Engineering Capstone, Fall 2026 · Required document 6*

| Field | Entry |
|---|---|
| Project | Shared Expense Management Tool |
| Team | LCMX Inc.: Colton "Cole" Hanson, Mick Leinbach, Lukas Viskovic, Xander McKie |
| Document owner | Xander McKie |
| Instructor | Shah, Syed Jawad Hussain |
| Sponsor | Commerce Bank mentors |
| Version and date | 2.1, December 7, 2026 |
| Status | Final for delivery. Every member's reported hours are in. |

## Revision history

| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | Oct 30, 2026 | Xander McKie | Roles, planned hours from the Iteration Plan, estimates for the remaining iterations |
| 1.1 | Nov 24, 2026 | Xander McKie | Status note; no actual hours logged |
| 1.2 | Dec 2, 2026 | Xander McKie | Status note; actual hours still blank |
| 2.0 | Dec 6, 2026 | Xander McKie | Rebuilt on the course effort template (task, role, owner, estimated, actual by member). Actual hours added from each member's reported weekly average: Cole 12 to 13, Xander 10 to 12, Lukas 6 to 8; Mick pending. Planned versus actual comparison and what it means for estimates. |
| 2.1 | Dec 7, 2026 | Xander McKie | Mick's reported average (2 to 3 hours a week) added; team totals, per-iteration actuals, chart and variance analysis recomputed for all four members. |

---

## 1 Summary

The plan put **626 person-hours** on the project from Iteration 0 (Sep 23) to delivery (Dec 7). The team worked an estimated **330 to 396**, which is 53% to 63% of plan. The plan assumed about 57 hours a week; the four members reported 30 to 36. That gap, together with dependencies between owners, is why Iterations 6 to 9 landed one to three weeks late, and it is the number any further sprint should be sized against (section 6).

| Member | Role | Planned (estimated) total | Actual total | Actual as share of plan | Planned per week | Actual per week |
|---|---|---|---|---|---|---|
| Lukas Viskovic | Backend lead | 194 | 66 to 88 | 34% to 45% | 17.6 | 6 to 8 |
| Colton "Cole" Hanson | Frontend and reader lead | 183 | 132 to 143 | 72% to 78% | 16.6 | 12 to 13 |
| Xander McKie | Testing and documentation lead | 150 (plus document hours outside the Iteration Plan) | 110 to 132 | 73% to 88% | 13.6 | 10 to 12 |
| Mick Leinbach | Database lead | 99 | 22 to 33 | 22% to 33% | 9.0 | 2 to 3 |
| **Team** | | **626** | **330 to 396** | **53% to 63%** | **56.9** | **30 to 36** |

"Actual" is a self-reported weekly average multiplied by 11 one-week iterations (Sep 21 to Dec 6). It is not a timesheet; section 3.2 explains why.

## 2 Roles and responsibilities

| Member | Role | Responsibilities | Deliverables owned | Backup |
|---|---|---|---|---|
| Colton "Cole" Hanson | Frontend and reader lead | React screens and the design system; responsive layout; route guards; receipt upload, status and review screens; budgets, report and notifications screens; the reader process; accessibility fixes | Web client, reader process | Xander |
| Mick Leinbach | Database lead | Schema and Alembic migrations; seeds; data rules; receipt, budget, activity and admin tables; analysis queries; maintenance scripts; source package | Database, seeds, F2 source package | Lukas |
| Lukas Viskovic | Backend lead | FastAPI routes; authentication and sessions; validation; split calculator and balances; settlements, budgets, analysis and admin routes; rate limiting; security fixes | API, security checklist | Mick |
| Xander McKie | Testing and documentation lead, scrum master | All seven documents; test plan, regression runs and test reports; receipt test set; Jira; README; Figma and HTML mockups; activity and admin pages; demo script; Selenium walkthrough | Documents 1 to 7, test reports, F1 presentation | Cole |

Shared by everyone: tests for your own code, at least one pull-request review per iteration, Jira kept current, stand-up at the start of each class and the Friday close-out.

## 3 How the estimate and the actuals were made

### 3.1 Estimates

1. **Planned (P):** hours the Iteration Plan put on each task (Xander's It0 and It1 tasks, Mick's ERD, and every task in It3 to It5).
2. **Estimated (E):** where the Iteration Plan gave no hours (most of It0 to It2) or had not been written (It6 to It10), hours were estimated from the Project Plan task list using It3 to It5 as the yardstick.
3. The unit is ideal hours of focused work. In-class meetings are not counted; close-outs and demo rehearsals are.

### 3.2 Actuals

Jira was set up for time logging, but no one logged time against stories (the Jira export has no values in Time Spent or Original Estimate). On Dec 6 each member reported their average hours per week for the semester. Actual hours here are that average, as a low-to-high range, times 11 one-week iterations. The figures include all project work (coding, testing, documents, meetings outside class). They cannot be split by task, so the task table in section 4 shows actuals at the iteration level, which is the template's subtotal level. Mick's figure was reported on Dec 7.

### 3.3 Assumptions

- Each iteration is one week, Monday to Friday; Thanksgiving week (It9) had three working days.
- Reported averages already include the lighter weeks (Thanksgiving, exams).
- No one left the team.

## 4 Effort by task

Layout follows the course effort template: tasks top to bottom in dependency order, role, owner (primary first), estimated hours by task and subtotal, and actual hours by member. Est. = estimated or planned person-hours. Actual columns are per-iteration hours from the reported weekly average (C = Cole, X = Xander, L = Lukas, M = Mick).

### 4.1 Preliminary and parallel tasks

| Task (dependencies top to bottom) | Role | Owner (primary; secondary) | Est. by task | Est. subtotal | Actual |
|---|---|---|---|---|---|
| **Architecture** | | | | **10** | Inside iteration actuals |
| Draft ERD and first migrations | Database lead | Mick | 10 (P) | | |
| System Architecture document | Architect, document owner | Xander; Cole, Mick, Lukas review | Not estimated | | Inside Xander's weekly hours |
| **Requirements** | | | | **n/a** | |
| Gather and write 16 use cases (Sep 16) | Requirements engineer | Team | Not estimated | | Inside weekly hours |
| Requirements Specification v2.0 | Requirements lead | Xander; team review | Not estimated | | Inside Xander's weekly hours |
| **Documentation** | | | | **n/a** | |
| Project Charter | Project manager | Xander | Not estimated | | Inside Xander's weekly hours |
| Project Plan | Project manager | Xander | Not estimated | | Inside Xander's weekly hours |
| Test Plan, Specification, Reports | Tester | Xander | In iteration tasks | | Inside Xander's weekly hours |
| Team Effort Estimation | Project manager | Xander | Not estimated | | Inside Xander's weekly hours |
| User Guide and API section | Tester, developers | Xander; Cole | In It10 | | Inside weekly hours |

Document hours were not estimated in the Iteration Plan (version 1.0 of this document said so). They are part of Xander's reported 10 to 12 hours a week, which is why his actuals exceed his share of the iteration estimates less than the others'.

### 4.2 Iterations

| Iteration and task | Role | Owner (primary; secondary) | Est. by task | Est. subtotal | Actual C | Actual X | Actual L | Actual M | Actual subtotal |
|---|---|---|---|---|---|---|---|---|---|
| **It0 Warm-up (Sep 23 to 25)** | | | | **28** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Scaffold React app; evaluate readers (SCRUM-26, 27) | Developer | Cole | 6 (E) | | | | | | |
| ERD, migrations, seed (SCRUM-22, 23) | Database lead | Mick | 10 (P) | | | | | | |
| Scaffold API; wire to schema (SCRUM-24, 25) | Developer | Lukas | 6 (E) | | | | | | |
| Jira, README, first tests (SCRUM-17 to 21, 28) | Project manager, tester | Xander | 6 (P) | | | | | | |
| **It1 Auth foundation (Sep 28 to Oct 2)** | | | | **33** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Registration and login forms (SCRUM-11, 12) | Developer | Cole | 10 (E) | | | | | | |
| Users table (SCRUM-16) | Database lead | Mick | 4 (E) | | | | | | |
| Register and login endpoints, validation (SCRUM-13 to 15) | Developer | Lukas | 12 (E) | | | | | | |
| Auth unit tests; close-out (SCRUM-17, 18) | Tester | Xander | 7 (P) | | | | | | |
| **It2 Sessions, profile (Oct 5 to 9)** | | | | **45** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Settings page, route guards, inline errors (SCRUM-38 to 41) | Developer | Cole | 14 (E) | | | | | | |
| Users extension, sessions table (SCRUM-36, 37) | Database lead | Mick | 5 (E) | | | | | | |
| Sessions, guest handling, profile, password and email change (SCRUM-31 to 35) | Developer | Lukas | 18 (E) | | | | | | |
| Tests, regression, README (SCRUM-42 to 44) | Tester | Xander | 8 (E) | | | | | | |
| **It3 Groups, events (Oct 12 to 16)** | | | | **69** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Group, settings, event and invite screens (SCRUM-68 to 71) | Developer | Cole | 21 (P) | | | | | | |
| Groups, members, events tables (SCRUM-62, 63) | Database lead | Mick | 7 (P) | | | | | | |
| Group, invite, member and event routes (SCRUM-64 to 67) | Developer | Lukas | 25 (P) | | | | | | |
| Tests, regression, guide, Figma styles (SCRUM-61, 72 to 75) | Tester, designer | Xander | 16 (P) | | | | | | |
| **It4 Expenses, splits, balances (Oct 19 to 23)** | | | | **87** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Add expense, split picker, balances page (SCRUM-83 to 85) | Developer | Cole | 24 (P) | | | | | | |
| Expenses, splits, balances, categories tables (SCRUM-76 to 78) | Database lead | Mick | 13 (P) | | | | | | |
| Split calculator, expense and balance routes (SCRUM-79 to 82) | Developer | Lukas | 27 (P) | | | | | | |
| Split and route tests, decisions, Figma prototype (SCRUM-86 to 90) | Tester, designer | Xander | 23 (P) | | | | | | |
| **It5 Prototype demo (Oct 26 to 30)** | | | | **34** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Consistency and phone pass (SCRUM-93, 94) | Developer | Cole | 11 (P) | | | | | | |
| Demo seed (SCRUM-91) | Database lead | Mick | 5 (P) | | | | | | |
| Bug fixes (SCRUM-92) | Developer | Lukas | 9 (P) | | | | | | |
| Demo script, regression, Figma final (SCRUM-95 to 98) | Tester | Xander | 9 (P) | | | | | | |
| **It6 Receipts: upload and reading (Nov 2 to 6)** | | | | **80** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Reader call; upload, reading and error screens (SCRUM-111 to 116) | Developer | Cole | 24 (E) | | | | | | |
| Receipts and items tables; seed rewrite (SCRUM-102 to 104) | Database lead | Mick | 12 (E) | | | | | | |
| Upload endpoint, errors, checks, status route (SCRUM-105 to 110) | Developer | Lukas | 24 (E) | | | | | | |
| Regression, decisions, 15-receipt set, upload tests (SCRUM-100, 101, 113, 117, 118) | Tester | Xander | 20 (E) | | | | | | |
| **It7 Review, assign, settle (Nov 9 to 13)** | | | | **70** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Connect reader; review, edit, settle, delete-picture screens (SCRUM-133 to 137) | Developer | Cole | 24 (E) | | | | | | |
| Item assignments, settlements, event tag, picture cleanup (SCRUM-124 to 127) | Database lead | Mick | 10 (E) | | | | | | |
| Items, confirm, edit and delete, settle, delete picture (SCRUM-128 to 132) | Developer | Lukas | 22 (E) | | | | | | |
| Regression, review-math and settle tests, accuracy run (SCRUM-119 to 123) | Tester | Xander | 14 (E) | | | | | | |
| **It8 Budgets, analysis, recurring (Nov 16 to 20)** | | | | **70** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| Category picker, budgets, report, bell (SCRUM-149 to 152) | Developer | Cole | 22 (E) | | | | | | |
| Category, budget, analysis, recurring, activity tables (SCRUM-138 to 142) | Database lead | Mick | 12 (E) | | | | | | |
| Category, budget, analysis, recurring, activity routes (SCRUM-144 to 147) | Developer | Lukas | 22 (E) | | | | | | |
| Regression, activity and admin pages, budget tests (SCRUM-153 to 155) | Tester | Xander | 14 (E) | | | | | | |
| **It9 Admin (Nov 23 to 25, 3 days)** | | | | **36** | 7 to 8 | 6 to 7 | 4 to 5 | 1 to 2 | 18 to 22 |
| Admin screens; own-screen pass | Developer | Cole | 10 (E) | | | | | | |
| Admin and log tables, first-admin script (SCRUM-143) | Database lead | Mick | 6 (E) | | | | | | |
| Admin routes (SCRUM-148) | Developer | Lukas | 12 (E) | | | | | | |
| Admin path tests; freeze close-out (SCRUM-156) | Tester | Xander | 8 (E) | | | | | | |
| **It10 Hardening (Nov 30 to Dec 4)** | | | | **62** | 12 to 13 | 10 to 12 | 6 to 8 | 2 to 3 | 30 to 36 |
| ADA checklist and screen-reader pass (SCRUM-158) | Developer | Cole | 14 (E) | | | | | | |
| Load check, source package, fresh seed (SCRUM-159, 160) | Database lead | Mick | 12 (E) | | | | | | |
| Security audit, rate limiting, fixes (SCRUM-157) | Developer | Lukas | 14 (E) | | | | | | |
| Full test pass and report; User Guide; this document (SCRUM-161, 162) | Tester | Xander | 22 (E) | | | | | | |
| **Final delivery (Dec 7)** | | | | **12** | | | | | Not yet worked |
| Presentation, live demo, source files (SCRUM-163) | Team | Xander; all | 12 (E) | | | | | | |
| **Total** | | | **626** | **626** | **132 to 143** | **110 to 132** | **66 to 88** | **22 to 33** | **330 to 396** |

The It9 actual row is the weekly average scaled to three working days (60%); the totals use the plain average times 11, because the reported averages already include that week.

```mermaid
xychart-beta
    title "Planned hours per week vs reported hours (whole team)"
    x-axis [It0, It1, It2, It3, It4, It5, It6, It7, It8, It9, It10]
    y-axis "Person-hours" 0 --> 80
    bar [28, 33, 45, 69, 87, 34, 80, 70, 70, 36, 62]
    line [33, 33, 33, 33, 33, 33, 33, 33, 33, 20, 33]
```

Bars: planned hours for the whole team in each iteration. Line: the team's reported weekly hours (midpoint 33 of 30 to 36; It9 at 60%).

## 5 Planned versus actual by member

| Member | It0 to It5 planned | It6 to It10 planned | Total planned | Actual (11 weeks) | Difference |
|---|---|---|---|---|---|
| Cole | 86 | 94 | 183 (incl. 3 for Dec 7) | 132 to 143 | 40 to 51 under plan |
| Xander | 69 | 78 | 150 (incl. 3) | 110 to 132 | 18 to 40 under plan |
| Lukas | 97 | 94 | 194 (incl. 3) | 66 to 88 | 106 to 128 under plan |
| Mick | 44 | 52 | 99 (incl. 3) | 22 to 33 | 66 to 77 under plan |

## 6 What the comparison means for estimates

- **The plan assumed more time than people had.** It asked about 57 hours a week from the team; the four members reported 30 to 36, so the plan was 1.6 to 1.9 times the team's capacity.
- **The task estimates were also high.** From Nov 2 to Dec 6 (five weeks) the team reported 150 to 180 hours, against 318 hours planned for It6 to It10, and every Must in those iterations still landed by Dec 6. The work took roughly half of its estimate.
- **The schedule slipped where work depended on another owner.** It1 to It5 finished on plan. Features that crossed owners (the reader, the receipt tables and routes, the Sprint 8 backend) landed one to three weeks late.
- **The backend gap is the largest.** Backend work for It8 and It9 landed between Nov 29 and Dec 4 rather than Nov 20 to 27.
- **Evidence-based sizing for any further sprint:** plan no more than each member's reported weekly hours (Cole 12 to 13, Xander 10 to 12, Lukas 6 to 8, Mick 2 to 3), multiply this semester's style of task estimate by 0.6, plan holiday weeks at 60%, and schedule cross-owner contracts at kickoff.
- **Logging:** if the team continued, each story would carry an original estimate and logged time in Jira so actuals could be compared per task, not only per person.

## 7 Risks to these numbers

| Risk | Effect | Response |
|---|---|---|
| Actuals are self-reported averages, not logs | Per-task variance cannot be shown | Ranges are reported instead of single numbers; method stated in 3.2 |
| Hours were reported as weekly averages on Dec 6 and 7, after the work | Ranges may be optimistic or pessimistic | Jira assignments (Cole 32, Lukas 36, Xander 39, Mick 26 stories in the export) and the git history are secondary evidence |
| Document hours were never estimated | Xander's plan understates his load | Noted in 4.1; included in his reported hours |
