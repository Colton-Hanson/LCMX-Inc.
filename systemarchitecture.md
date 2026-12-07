# System Architecture: Shared Expense Management Tool

*CS451R Agile Software Engineering Capstone · Required document 4*

| Document field | Team entry |
|---|---|
| Project title | Shared Expense Management Tool |
| Team name | LCMX Inc. |
| Team members | Colton "Cole" Hanson (frontend, receipt reader), Mick Leinbach (database), Lukas Viskovic (backend), Xander McKie (testing, documentation, Figma designs) |
| Student document owner | Xander McKie |
| Instructor | Shah, Syed Jawad Hussain |
| Sponsor or client | Commerce Bank mentors |
| Version and date | 2.3, December 7, 2026 |
| Approval status | Approved. Accepted by the team Dec 6, 2026 (section 18). |
| Implementation baseline | `main` at commit `34f4cea` (Dec 6, 2026). The views were reviewed at `c4bbcd2`; `34f4cea` adds only web-client accessibility fixes and documentation, so every view still holds. |

> Repository: <https://github.com/Colton-Hanson/LCMX-Inc.>
>
> **Status legend used throughout:** ✅ **Implemented** (in `34f4cea` and covered by a passing test) · 🔵 **Proposed** (decided, not built). Nothing in this version is "in progress": every element is either in the baseline commit or proposed.

## Revision history

| Version | Date | Author | Summary of change | Reviewer or approval |
|---|---|---|---|---|
| 0.1 | Oct 29, 2026 | Xander McKie | Initial draft from the Charter, Requirements and repository | Pending team review |
| 1.0 | Oct 29, 2026 | Xander McKie | First complete version for the repository | Pending (Cole, Mick, Lukas) |
| 1.1 | Nov 24, 2026 | Xander McKie | Status snapshot; receipt, settlement and group-list interfaces updated | Pending team review |
| 1.2 | Dec 2, 2026 | Xander McKie | Activity and site-admin counts added; `GET /users` removed | Pending Cole, Mick, Lukas |
| 2.0 | Dec 6, 2026 | Xander McKie | Every view, diagram and table synchronized with one baseline, commit `c4bbcd2`. Receipt reader drawn as its own deployed process with its job claim, authentication, status updates and retries. Reader decision recorded (local Qwen target, Haiku fallback). Actual demo deployment, TLS position, database location, secrets source and fallback plan documented. Security blockers closed with test and probe evidence. Requirement IDs moved to Requirements v2.0. Reviews recorded. | Approved Dec 6: Cole Hanson, Mick Leinbach, Lukas Viskovic |
| 2.1 | Dec 7, 2026 | Xander McKie | Baseline moved to `34f4cea`: the web client makes the page inert under a dialog and shows focus rings on script-focused messages. No component, interface, table or deployment change. Dec 7 results recorded in sections 13 and 16 (keyboard and screen-reader pass, 4-device laptop load check, Cole's 95.7% Qwen run outside the app). | Xander McKie, document owner |
| 2.2 | Dec 7, 2026 | Xander McKie | Deployment view redrawn: HTTPS on the demo laptop with a local certificate on Vite and Uvicorn, devices on the room network, Qwen as the demo reader and Haiku as the fallback. ADR-12 and ADR-16 amended (Requirements CHG-016, CHG-017). AR-11 and AR-12 added. | Xander McKie, document owner |
| 2.3 | Dec 7, 2026 | Xander McKie | Section 13.3 OWASP Top 10 (2021) check added. Demo is a recorded video for the Dec 11 Zoom presentation (Requirements CHG-018). Accessibility and responsive evidence from the Dec 7 scan of every screen. Cleanup run recorded (Q-009). | Xander McKie, document owner |

## Contents

1. [Architecture overview](#1-architecture-overview)
2. [Architecture drivers](#2-architecture-drivers)
3. [Stakeholders and concerns](#3-stakeholders-and-concerns)
4. [Architecture at a glance](#4-architecture-at-a-glance)
5. [System context view](#5-system-context-view)
6. [Logical view](#6-logical-view)
7. [Process and runtime view](#7-process-and-runtime-view)
8. [Development view](#8-development-view)
9. [Deployment view](#9-deployment-view)
10. [Use case view](#10-use-case-view)
11. [Data architecture](#11-data-architecture)
12. [Interfaces and APIs](#12-interfaces-and-apis)
13. [Security and privacy](#13-security-and-privacy)
14. [Quality attributes](#14-quality-attributes)
15. [Architecture decisions](#15-architecture-decisions)
16. [Traceability and risks](#16-traceability-and-risks)
17. [Architecture evolution](#17-architecture-evolution)
18. [Review and submission](#18-review-and-submission)

---

# 1 Architecture overview

## 1.1 Purpose and scope

This document describes the web client, REST API, PostgreSQL database, receipt reader process, maintenance scripts, automated tests and demo deployment of the Shared Expense Management Tool. It is for the four team members, the instructor and the sponsor. A teammate should be able to follow a request from the browser to the database and back, find where every piece of data lives, and see why each major decision was made.

**Out of scope:** the internal design of third-party libraries and of the model service, any real bank connection, and any movement of money. The application only *records* that a debt was settled outside the app (Requirements BR-SET-01, FR-SPL-17).

## 1.2 Architecture status

| Item | Team entry |
|---|---|
| Architecture version | 2.0, Dec 6, 2026 |
| Current status | Implemented. Every element below is in the baseline except the Qwen reader adapter (🔵), which runs on the demo laptop and is committed Dec 7. The laptop's HTTPS certificate is deliberately kept out of the repo. |
| Implementation baseline | `main` at `34f4cea` (Dec 6, 2026), which adds the three accessibility fixes to `c4bbcd2`. Frontend re-run on `34f4cea` Dec 7: 686 passed in 47 files, build succeeded. `c4bbcd2` was verified Dec 6: backend pytest 376 passed, frontend Vitest 686 passed in 47 files, reader pytest 40 passed, `npm run build` succeeded. Alembic head `f86a0b3c25d7`. |
| Known gaps | (1) The live demo uses the Qwen reader on the laptop, but its adapter is not in `34f4cea`; Cole commits it Dec 7 (ADR-12, Requirements CHG-017). The Haiku 5.5 fallback is the only reader in the repo. Cole's tuned Qwen run reached 95.7%. (2) The 7-day picture cleanup and recurring-bill jobs exist but no scheduler runs them on the demo laptop; they are run by hand, and Mick ran the cleanup Dec 7 (Q-009). (3) The reader has no explicit timeout and does not recover a receipt stuck in `reading` (Q-010). (4) The rate limiter counts per process, which matches the single-worker demo. (5) The admin dashboard screen shows counts and the log; granting and revoking other admins is API-only. (6) HTTPS on the demo laptop uses a local certificate that each device must trust; the certificate and its settings are not in the repo, and plain-HTTP behavior has not been checked (ADR-16). |
| Next update | When the Qwen adapter is committed (Dec 7), or if the demo moves to a shared host. |

## 1.3 Short architecture narrative

The Shared Expense Management Tool is a web app for people who share costs: roommates, partners, families and groups on an outing. A customer belongs to **groups**; a group can have **events** that involve only some of its members; any member can add an **expense**, which is divided into **splits**; the splits roll up into pairwise **balances**. A **receipt** picture can be uploaded and read by a model so line items do not have to be typed, but a person always reviews and assigns the items before anything touches a balance. **Budgets**, a **monthly report**, **activity** and **notifications** read from the same ledger. Commerce Bank staff use a separate **site admin** login that shows counts only.

Technically it is a three-tier web application plus one worker process. The React single-page app (Vite, Bootstrap 5) calls the FastAPI service as JSON through the Vite `/api` proxy, so the session cookie stays on one origin. FastAPI validates, authenticates, authorizes and applies business rules, then reads and writes PostgreSQL 16 through SQLAlchemy. Uploaded receipt files are written to a private folder. A separate **reader process** polls the database for uploaded receipts, sends the picture to the model service, and writes the structured result back. Think of it like a restaurant: the React app is the dining room, FastAPI is the kitchen that checks every order, PostgreSQL is the pantry with the one true record, and the reader is a prep cook in a back room who picks up tickets from the rail, asks an outside specialist to read them, and puts the result back on the rail for the chef to check.

---

# 2 Architecture drivers

## 2.1 Key use cases

Use case IDs are from [projectrequirements.md](projectrequirements.md) v2.0.

| Use case ID | Use case | Why it affects architecture | Related view or decision |
|---|---|---|---|
| UC-ACC-01, UC-ACC-02, UC-GST-01 | Register, log in, guest redirect | Hashed passwords, server-side sessions, an auth dependency on every protected route, a browser route guard | Security, runtime; ADR-09, ADR-10 |
| UC-GRP-01 to UC-GRP-03 | Groups, members, events | Group membership is the authorization boundary for almost every query | Logical, data; ADR-05 |
| UC-EXP-01, UC-EXP-07 | Add expense and split | Cent-exact split engine and one transaction for expense, splits and balances | Runtime Flow A, data |
| UC-EXP-04, UC-EXP-02 | Upload, read, review | External model, private file storage, a separate worker process, mandatory human review | Runtime Flow B, deployment; ADR-07, ADR-12, ADR-13 |
| UC-SET-01 | Settle up | Settlement ledger; must never claim to move money; concurrent balance updates | Data, runtime 7.2 |
| UC-BUD-01, UC-ANL-01 | Budgets and analysis | Append-only goal revisions; aggregate queries over a date range | Data, logical |
| UC-ADM-01, UC-ADM-02 | Site admin | Separate identity tables and sessions; a boundary middleware that refuses and logs crossings | Security; ADR-14 |

## 2.2 Quality attribute scenarios

| Quality ID | Quality scenario | Measure or response | Architecture effect | Result at `c4bbcd2` |
|---|---|---|---|---|
| QA-01 | An anonymous visitor requests any internal page or protected API route. | Browser redirects to login; API returns 401 with no hint the resource exists. | `get_current_user` and `require_site_admin` dependencies; `RequireAuth`; a test that fails if a route omits them | ✅ `test_protected_routes_declare_authentication`; probe 401 |
| QA-02 | A customer requests another group's expense, receipt, budget or analysis by ID; a site admin calls a customer route. | Denied; nothing returned; admin crossing logged. | Membership check per request; `admin_boundary` middleware | ✅ negative tests in every route file; `test_every_blocked_admin_path` |
| QA-03 | A $100.00 bill is split three ways. | Shares are 33.34, 33.33, 33.33 and the extra cent is named. | `split_calculator`, `NUMERIC(10,2)` | ✅ `test_split_calculator` |
| QA-04 | The model misreads a receipt or is unreachable. | Receipt becomes `failed`; the screen says reading failed (distinct from upload failure) and offers manual entry; nothing reaches a balance. | Reader is a separate process; strict schema; human review | ✅ reader tests (40), `test_reading_failure_is_its_own_state` |
| QA-05 | A customer opens the app on a 390 px phone and on a desktop. | All core flows work; no horizontal scroll; menu collapses under 768 px. | Bootstrap grid; touch-sized controls | ✅ Selenium walkthrough; Dec 6 phone polish |
| QA-06 | 10 signed-in customers use the core screens at once on the demo dataset for 60 s. | p95 at most 1 s for reads and 2 s for writes, 0 errors (NFR-PER-01). | Indexed foreign keys; group row lock only on writes; compact JSON | ✅ `e2e/loadcheck.py`: 3,054 requests, 0 errors, p95 344 ms overall, writes p95 451 ms (Dec 6, workspace); 4 devices on the demo laptop, no errors (Dec 7) |
| QA-07 | A developer changes balance logic. | One command per suite runs the tests and catches the regression before merge. | pytest, Vitest, synthetic fixtures | ✅ 376 + 686 + 40 passing |
| QA-08 | Someone floods login, registration or upload. | The 16th login in 60 s from one address gets 429 with `Retry-After`. | Process-local rate limiter middleware (ADR-15) | ✅ `test_it10_rate_limit`; probe |

## 2.3 Constraints, assumptions and architecture risks

| Type | Statement | Source | Architecture effect | Owner or validation |
|---|---|---|---|---|
| Constraint | Use only fabricated financial data | Sponsor brief | No bank or payment integration; no card fields in any table | Whole team; NFR-PRIV-01 |
| Constraint | PostgreSQL is the database; passwords stored only as hashes | Charter | Docker `postgres:16`; Argon2 | Mick, Lukas |
| Constraint | Exactly one CSS framework | Sponsor brief | Bootstrap 5 only | Cole; NFR-MNT-02 |
| Constraint | Works on phone and PC browsers | Charter | Responsive SPA, no native app | Cole |
| Constraint | Final delivery Dec 7, 2026 | Course schedule, CHG-007 | Scope cut before dates move | Xander |
| Constraint | Unit tests required. Charter named unittest; the code uses pytest and Vitest | Charter, CHG-010 | `backend/tests`, `frontend/tests`, `temporary-reader/tests` | ADR-04 |
| Assumption | The demo laptop has Docker, Python 3.12 and Node 22 | README | Local deployment (ADR-16) | Xander checks the morning of Dec 7 |
| Assumption | The Anthropic API is reachable from the demo laptop | ADR-12 | Fallback reader works; otherwise manual entry | Cole |
| Risk | Model misreads receipts | Charter r1 | Mandatory review; strict schema; accuracy run (NFR-PER-02) | Cole; AR-01 |
| Risk | Sponsor drift toward real bank integration | Charter r7 | Context diagram has no bank edge | Xander |

---

# 3 Stakeholders and concerns

| Stakeholder | Main concerns | Architecture information needed | View or evidence |
|---|---|---|---|
| Commerce Bank mentors | Safe, inside scope, admin privacy | No bank edge; admin boundary; synthetic data | Sections 5, 13; ADR-14 |
| Instructor | Required views, consistency, evidence | All views from one baseline; traceability; review record | Sections 1.2, 16, 18 |
| Customers | Correct balances, privacy, speed | Single balance source; membership checks; measured performance | Sections 11, 13, 14 |
| Group admins | Control over members, goals, deletes | Role checks per group | Sections 6.2, 12 |
| Site admins | Health without customer data | Counts-only API; access log | Sections 12, 13 |
| Developers | Clear module boundaries, runnable setup | Layered backend, one API client file, README quick start | Sections 6, 8 |
| Testers | Repeatable tests, seed data, failure paths | Test commands, seed scripts, reader fake client | Sections 8, 14 |

---

# 4 Architecture at a glance

## 4.1 Selected architecture style

**Style:** client-server, three-tier, with a layered REST API (routes → services → models → database) and one **worker process** that communicates with the API only through the database (shared-database integration). One API process, one database, one worker. No microservices.

**Why:** four students, one semester. A single deployable API is the simplest thing that meets every requirement and runs from the README. The layers keep Lukas's API code, Mick's data code and Cole's frontend from stepping on each other. The reader is a separate process because model calls are slow (seconds) and can fail, and an upload request must not wait on them (ADR-13). A small restaurant needs one kitchen with clear stations, not separate buildings; the reader is the one station that works off its own ticket rail.

## 4.2 Major architecture elements

| Element | Responsibility | Important interface | Data owned or used | Team owner | Status |
|---|---|---|---|---|---|
| Web client | 23 routed screens, client validation, route guards, calls to the API | HTTPS/HTTP JSON via `/api` | Temporary UI state only | Cole | ✅ |
| API service | Authenticates, validates, authorizes, applies rules, returns structured errors, rate-limits | 56 REST routes; OpenAPI at `/api/docs` | All application data through SQLAlchemy | Lukas | ✅ |
| Split and balance engine | Divides amounts to the cent; updates pairwise balances in one transaction | Service functions | Expenses, splits, balances | Lukas | ✅ |
| Database | Persistent storage; constraints enforce money and status rules | SQL via SQLAlchemy 2; Alembic migrations (42, head `f86a0b3c25d7`) | All tables in section 11 | Mick | ✅ |
| Receipt file store | Holds uploaded receipt files and profile photos privately | Filesystem `backend/uploads/` (git-ignored); never served statically | Receipt pictures, profile photos | Lukas | ✅ |
| Reader process (fallback) | Claims uploaded receipts, preprocesses a copy, calls the model, validates, writes items and status | Database (INT-003); Anthropic Messages API (INT-002) | Receipts, items | Cole | ✅ |
| Reader adapter (Qwen, demo reader) | Same output contract from Qwen3.5-2B Q4_K_M (LoRA-tuned, GPU) with RapidOCR (CPU) | Local model | Receipts, items | Cole | 🔵 Runs on the demo laptop; commit due Dec 7 |
| Maintenance scripts | Daily picture cleanup and recurring bills; first-admin bootstrap | `python -m scripts.*` (INT-005) | Receipts, expenses, admin users | Mick | ✅ (not scheduled) |
| Admin boundary | Refuses and logs crossings between admin and customer routes | ASGI middleware | Admin access log | Lukas | ✅ |
| Test suites | Automated checks | `pytest`, `npm test` | Test database `shared_expense_sprint4_test`, fake reader client | Xander and all | ✅ |

---

# 5 System context view

## 5.1 Context diagram

*Title: System context. Version 2.2, Dec 7, 2026. Legend: solid arrow = in the repo at `34f4cea`; dashed = runs on the demo laptop, not yet in the repo. There is deliberately no edge to a bank.*

```mermaid
flowchart LR
    G["Guest<br/>(browser)"]
    C["Customer<br/>(phone or PC browser)"]
    SA["Site admin<br/>(Commerce Bank staff)"]
    OP["Operator<br/>(runs daily scripts)"]
    S["Shared Expense<br/>Management Tool"]
    A["Anthropic Messages API<br/>Claude Haiku 5.5<br/>(fallback reader model)"]
    Q["Local Qwen + RapidOCR<br/>(demo reader, on the laptop)"]

    G -->|"login and register only"| S
    C -->|"groups, expenses, receipts,<br/>settle, budgets, report (JSON)"| S
    SA -->|"admin login, counts,<br/>grant or revoke admins"| S
    OP -->|"cleanup and recurring jobs"| S
    S -->|"fallback: receipt file + prompt<br/>over HTTPS, JSON items back"| A
    S -.->|"demo reader: same contract,<br/>local (commit due Dec 7)"| Q
```

## 5.2 Context explanation

| Actor or external system | Interaction with the system | Information exchanged | Trust or dependency concern | Status |
|---|---|---|---|---|
| Customer | Uses the browser app | Credentials, groups, expenses, receipt pictures, goals | Must see only groups where they are an accepted member | ✅ |
| Guest | Reaches login and register | Credentials on submit | Untrusted; every other route refuses | ✅ |
| Site admin | Separate admin login and dashboard | Four counts, access log, admin accounts | Must never receive customer data | ✅ |
| Operator | Runs scripts from `backend/` | None beyond logs | Uses the backend's own database credentials | ✅ |
| Anthropic Messages API | Called by the reader process only | Receipt file bytes and a fixed prompt out; JSON back. No names, emails, groups or sessions. | Output is untrusted: strict schema, then human review. Needs internet and an API key. | ✅ |
| Local Qwen reader | Demo reader; replaces the hosted call | Same as above, on the laptop; nothing leaves it | Cole's tuned run reached 95.7%; re-measure once the adapter is in the repo | 🔵 Commit due Dec 7 |
| Email service | None. Invitations and notifications are in-app; email-change tokens are demo-only. | n/a | n/a | Not used |
| Bank or payment network | None, by design | None | Out of scope | n/a |

---

# 6 Logical view

## 6.1 Container diagram

*Title: Containers. Version 2.0, Dec 6, 2026. All containers run on the demo laptop (section 9).*

```mermaid
flowchart TB
    subgraph Browser
      FE["React SPA<br/>Vite + Bootstrap 5<br/>(Cole)"]
    end
    subgraph Laptop["Demo laptop"]
      VITE["Vite dev server :5173<br/>serves SPA, proxies /api"]
      API["FastAPI + Uvicorn :8000<br/>1 worker; routes, services,<br/>rate limit, admin boundary<br/>(Lukas)"]
      FS[("backend/uploads/<br/>receipts and profile photos<br/>private, git-ignored")]
      RD["Reader process<br/>temporary-reader/worker.py<br/>polls every 2 s<br/>(Cole)"]
      JOBS["Scripts<br/>cleanup_receipt_pictures<br/>process_recurring_expenses<br/>make_site_admin<br/>(Mick)"]
      DB[("PostgreSQL 16<br/>Docker volume pgdata<br/>(Mick)")]
    end
    LLM["Anthropic Messages API"]

    FE -->|"HTTP JSON /api/* + session cookie"| VITE
    VITE -->|"proxy, strips /api"| API
    API -->|"SQL (SQLAlchemy)"| DB
    API -->|"write and read files"| FS
    RD -->|"claim uploaded, write read or failed<br/>(SQL, SKIP LOCKED)"| DB
    RD -->|"read file bytes"| FS
    RD -->|"HTTPS, x-api-key"| LLM
    JOBS -->|"SQL"| DB
    JOBS -->|"delete expired files"| FS
```

## 6.2 Component view

Backend components inside the API container (`backend/app`). Every component is ✅ at `c4bbcd2`.

| Component | Responsibility | Depends on | Provided interface | Requirement or use case |
|---|---|---|---|---|
| `routes/auth` | Register, login, me, logout, change password | `core/security`, `schemas/auth` | `/auth/*` | UC-ACC-01, UC-ACC-02 |
| `routes/profile` | Profile, email change with token, profile photo | `core/security` | `/profile/*` | UC-ACC-03 |
| `routes/groups`, `invitations`, `memberships` | Groups, invitations, member list and removal with balance check, split default | `api/dependencies` | `/groups/*` | UC-GRP-01, UC-GRP-02, UC-EXP-07 |
| `routes/events` | Events as member subsets | groups | `/events`, `/groups/{id}/events` | UC-GRP-03 |
| `routes/expenses` | Create, list, balances | `split_calculator`, `expense_validation`, `expense_persistence` | `/expenses`, `/groups/{id}/expenses`, `/balances` | UC-EXP-01 |
| `routes/expense_mutations` | Edit (creator or admin) and delete (admin) with balance recompute | `expense_persistence` | `PUT`, `DELETE /expenses/{id}` | UC-EXP-05 |
| `routes/receipts` | Upload with type, size, pixel and PDF checks; status; manual receipt | file store | `/receipts`, `/receipts/{id}`, `/receipts/manual` | UC-EXP-04 |
| `routes/receipt_items`, `receipt_confirmation` | Correct items; confirm into an expense atomically; edit a confirmed receipt | `receipt_amounts`, `split_calculator` | `/receipts/{id}/items`, `/confirm`, `/confirmed` | UC-EXP-02 |
| `routes/receipt_management` | Get or delete picture; attach | file store | `/receipts/{id}/picture`, `/attach` | UC-EXP-03 |
| `routes/settlements` | Record and list settlements under a group row lock | balances | `/groups/{id}/settlements` | UC-SET-01 |
| `routes/budgets` | Group and personal goals, append-only revisions | `budget_rules` | `/groups/{id}/budgets/*`, `/budgets/me/*` | UC-BUD-01 |
| `routes/analysis` | Totals, member and store metrics for up to 12 months | `analysis_rules` | `/groups/{id}/analysis` | UC-ANL-01 |
| `routes/activity` | Private activity list; notifications and read flags | `activity_persistence`, `activity_notification_rules` | `/activity`, `/notifications/*` | UC-SOC-01, UC-SOC-02 |
| `routes/admin` | Admin login, me, logout, summary, access log, list, grant, revoke | `admin_access_rules` | `/admin/*` | UC-ADM-01, UC-ADM-02 |
| `api/admin_boundary` | Refuses admin sessions on customer routes and customer sessions on admin routes; logs each refusal | admin tables | ASGI middleware | FR-ADM-05, FR-ADM-07 |
| `api/rate_limit` | 60 s fixed window per client address: login 15, admin login 15, register 10, upload 20 | none | ASGI middleware | NFR-SEC-05 |
| `api/dependencies` | `get_current_user` (cookie → session hash → user) | `sessions` | FastAPI dependency | NFR-SEC-04 |
| `core/security` | Argon2 hashing, session token and hash, cookie settings from environment | none | Functions | NFR-SEC-02 |
| `services/receipt_cleanup` | 7-day picture expiry; continues after one failure | file store | Function used by the script | FR-EXP-34 |
| `services/recurring_expenses`, `recurrence_rules` | One copy per due month; day clamping | `expense_persistence` | Function used by the script | UC-EXP-06 |
| `routes/health` | Liveness | none | `GET /health` | NFR-REL-01 |

Frontend components (`frontend/src`): `pages/` (Login, Register, Home, Groups, Group, Group Settings, Create Group, Create Event, Add Expense, Balances, Receipt Upload, Receipt Status, Receipt Review, Receipt Edit, Budgets, Report, Activity, Settings, Admin Login, Admin Dashboard, Admin Denied); `components/` (header, notifications bell, dialogs, receipt and report widgets, `RequireAuth`); `api/` (the only place that calls the backend); `lib/` (validators, split, balance, receipt and report math, hooks). Two `/dev/*` preview pages load only in development builds. Theme: dark "Warm Teal" (primary `#3bb4b0`).

Reader components (`temporary-reader/`): `worker.py` (poll, claim, save, mark failed, call cap), `reader.py` (request building, streaming call, strict schema, one retry), `preprocess.py` (OpenCV crop, deskew and level on a copy; any doubt sends the original), `Start_Receipt_Reader.bat` (sets up its own virtual environment and asks once for the key).

---

# 7 Process and runtime view

## 7.1 Key request or event flows

**Flow A: add an expense with an even split (✅)**

```mermaid
sequenceDiagram
    actor User
    participant FE as React app
    participant API as FastAPI
    participant DB as PostgreSQL
    User->>FE: Title, amount, category, group, payer, participants
    FE->>API: POST /api/expenses (cookie)
    API->>API: Session → user, validate schema (422 on bad input)
    API->>DB: Lock group row (SELECT ... FOR UPDATE)
    API->>API: Check payer and participants are accepted members, compute shares to the cent
    API->>DB: Insert expense + splits, update pairwise balances, activity rows (one transaction)
    alt any step fails
        DB-->>API: error
        API-->>FE: 4xx or 5xx, nothing saved
    else ok
        DB-->>API: commit
        API-->>FE: 201 expense with shares
        FE-->>User: New expense and updated balance
    end
```

**Flow B: receipt upload, reading by the separate reader process, and review (✅ with the fallback reader)**

```mermaid
sequenceDiagram
    actor User
    participant FE as React app
    participant API as FastAPI
    participant FS as uploads/receipts
    participant DB as PostgreSQL
    participant RD as Reader process
    participant LLM as Anthropic API
    User->>FE: Choose file, gallery photo or camera
    FE->>API: POST /api/receipts (multipart)
    API->>API: Rate limit 20/min, type, 10 MB, 25 MP, PDF checks
    alt invalid
        API-->>FE: 413 or 422 with cause and fix, nothing stored
    else valid
        API->>FS: Write private file
        API->>DB: receipts row, status uploaded
        API-->>FE: 201 receipt id
    end
    loop every 2 s
        RD->>DB: SELECT oldest uploaded FOR UPDATE SKIP LOCKED, set reading
    end
    RD->>FS: Read file bytes
    RD->>RD: Preprocess a copy (crop, deskew), PDFs unchanged
    RD->>LLM: Stream request: file + prompt, key from temporary-reader/.env
    alt bad JSON, early stop, or no items
        RD->>LLM: One more attempt
    end
    alt still bad, or request error
        RD->>DB: status failed (row lock, only if still reading)
    else valid JSON
        RD->>DB: items, amounts, status read (row lock, only if still reading)
    end
    FE->>API: GET /api/receipts/{id} (poll)
    API-->>FE: status and items
    User->>FE: Correct items, assign people, Save
    FE->>API: PUT /receipts/{id}/items, POST /receipts/{id}/confirm
    API->>DB: Lock group, items, shares, expense, splits, balances, status confirmed (one transaction)
    API-->>FE: 201 expense
```

**Flow C: admin boundary (✅)**

1. Every request passes the rate limiter, then `admin_boundary`.
2. If the cookie belongs to an active admin session and the path is a customer route, the middleware returns 403 and writes an `admin_access_logs` row (actor, method, path, reason, time).
3. If the cookie belongs to a customer session and the path is an admin route, the same: 403 and a log row. The browser shows `/admin/denied`.
4. Otherwise the route runs with its own dependency (`get_current_user` or `require_site_admin`).

## 7.2 Processes, concurrency, state and failure

| Concern | Design decision | Failure behavior | How the team tests or observes it |
|---|---|---|---|
| Session state | Random token in an HttpOnly, SameSite=Lax cookie; SHA-256 hash in `sessions` (customers) or `admin_sessions` (admins); expiry `SESSION_EXPIRE_HOURS` (168) | Expired or revoked session gives 401; browser goes to login | `test_auth`, `routeGuard.test.jsx` |
| Concurrent balance updates | Expense create, edit, delete, receipt confirm and settlement lock the group row before reading balances | Two writes to one group serialize; no lost update | `test_it7_financial_consistency`; load check with concurrent `POST /expenses` (0 errors) |
| Multi-row writes | One transaction per business action | Any failure rolls back everything | `test_failed_balance_update_rolls_back_expense`, `test_failed_database_commit_removes_saved_file` |
| Reader job claims | `SELECT ... FOR UPDATE SKIP LOCKED`, oldest first; write-back only if status is still `reading` | Two readers never take the same receipt; a late result after a reset is dropped | Reader tests |
| Receipt state | `uploaded` → `reading` → `read` → `confirmed`, or `failed`; unconfirmed pictures → `abandoned` after 7 days | Unconfirmed receipts never affect balances | Receipt and cleanup tests |
| Reader to model | Streaming request; SDK default timeout 600 s; transport retries off; one more attempt on a bad reply; optional call cap | Receipt `failed`, error logged, worker keeps polling. A crash while `reading` leaves the receipt stuck until reset (Q-010). | `test_two_bad_replies_raise`, reader log |
| Rate limiting | In-memory fixed window inside the API process | Restart resets counts; more than one worker would not share counts (single worker by design) | `test_it10_rate_limit` |
| Last admin | Revoke locks all active admin rows in id order | Concurrent revocations cannot remove the last admin | `test_grant_and_revoke_admin` |
| Cancelled flows | Drafts live only in the browser until save | No partial rows | Frontend tests |
| Database down | Generic 5xx, no stack trace; `/health` fails | Customer retries | Manual |

---

# 8 Development view

## 8.1 Source and module organization

| Repository path | Purpose | Main dependencies | Build or test command | Owner |
|---|---|---|---|---|
| `backend/app/api/routes` | 19 router files, 56 routes | FastAPI, Pydantic | `uvicorn app.main:app --reload` (port 8000) | Lukas |
| `backend/app/api/*.py` | `dependencies`, `rate_limit`, `admin_boundary` | none | n/a | Lukas |
| `backend/app/services` | Business rules: split, validation, persistence, receipts, budgets, analysis, recurrence, activity, admin, cleanup | models | n/a | Lukas, Mick |
| `backend/app/core`, `app/db`, `app/schemas` | Security, database session, request and response models | `pwdlib`, PyJWT, SQLAlchemy | n/a | Lukas |
| `backend/models.py` | All SQLAlchemy models and check constraints | SQLAlchemy 2 | n/a | Mick |
| `backend/alembic` | 42 migrations, single head `f86a0b3c25d7` | Alembic | `alembic upgrade head` | Mick |
| `backend/scripts` | `cleanup_receipt_pictures`, `process_recurring_expenses`, `make_site_admin`, `dev-postgres.sh` | backend models | `python -m scripts.<name>` | Mick, Xander |
| `backend/seed.py`, `seed_monthly_report.py` | Small seed (tests import it) and the demo seed (7 users, 3 groups, 262 expenses; refuses non-dev databases) | models | `python seed_monthly_report.py --refresh` | Mick, Cole |
| `backend/tests` | 41 test files, 376 tests | pytest | `python -m pytest -q` | All; Xander tracks |
| `frontend/src` | SPA: `pages`, `components`, `api`, `lib` | React, Vite, Bootstrap 5 | `npm install`, `npm run dev` (port 5173), `npm run build` | Cole |
| `frontend/tests` | 47 test files, 686 tests | Vitest, Testing Library | `npm test` | Cole, Xander |
| `temporary-reader/` | Reader process and its 40 tests | `anthropic`, OpenCV, numpy, backend models | `Start_Receipt_Reader.bat`; `.venv\Scripts\python.exe -m pytest` | Cole |
| `e2e/` | Selenium user-guide walkthrough and screenshots | Selenium | `pytest -q` with the stack running | Xander |
| `docker-compose.yml` | PostgreSQL 16 service `db`, volume `pgdata` | Docker | `docker compose up -d` | Mick |
| Project documents (`*.md` at the root) | Charter, requirements, plan, architecture, test plan, specification and reports, effort, user guide | none | n/a | Xander |
| `db_starter_old/`, `shared_expense_db.zip` | Early database starter kept for reference; not used | none | n/a | Mick |

**Quick start (from the README):** `docker compose up -d`; in `backend/` create a Python 3.12 virtual environment, `pip install -r requirements.txt`, copy `.env.example` to `.env` and fill in `DATABASE_URL` and `EMAIL_VERIFICATION_SECRET`, run `alembic upgrade head`, then `uvicorn app.main:app --reload`; check `http://localhost:8000/health`; in `frontend/` run `npm install` and `npm run dev` and open `http://localhost:5173`; to read receipts, double-click `temporary-reader/Start_Receipt_Reader.bat`.

## 8.2 Team and integration structure

The module split follows the team split: Cole owns the frontend and the reader, Lukas the API, Mick the schema and scripts, Xander the tests and documents. The interfaces between modules (section 12 and section 11) are where the team must talk; Conway's Law works in our favor as long as those contracts are agreed first. The one boundary that cut across owners was receipts (Mick's tables, Lukas's routes, Cole's screens and reader), which is why it needed the Sprint 8 database integration contract and a migration reconciliation (`f86a0b3c25d7`).

Integration rules in use:

- Work is tracked in Jira (SCRUM project); stories carry their requirement IDs.
- Feature branches (for example `lukas-it7`, `frontend-sprint7`, `sprint-8-database-part-2`) merge to `main` by pull request reviewed by someone other than the author.
- A migration merges before the endpoint that uses it; `test_alembic_has_a_single_head` fails if two heads appear.
- Backend and frontend agree request and response shapes at kickoff; the frontend builds against mocked responses until the endpoint lands.
- Definition of Done: merged, automated test passing, reviewed by someone else, runnable from the README.

---

# 9 Deployment view

## 9.1 Deployment diagram

*Title: Deployment for release 1.0 (the demo video for the Dec 11 Zoom presentation is recorded on this laptop). Version 2.2, Dec 7, 2026. Legend: solid = how the demo runs; dashed = fallback reader.*

```mermaid
flowchart LR
    subgraph N["Room network"]
      DEV["Phones and laptops<br/>(4 tested Dec 7)"]
    end
    subgraph L["Presenter laptop (Windows), the only demo host"]
      BR["Browser on the laptop"]
      V["Vite dev server :5173<br/>HTTPS, local certificate<br/>/api proxy"]
      U["Uvicorn :8000<br/>HTTPS, local certificate<br/>1 worker, COOKIE_SECURE=true"]
      D[("Docker postgres:16 :5432<br/>db shared_expense_dev<br/>volume pgdata")]
      F[("backend/uploads/")]
      R["Reader process<br/>polls uploaded receipts"]
      Q["Qwen3.5-2B Q4_K_M on the GPU<br/>RapidOCR on the CPU<br/>(adapter commit due Dec 7)"]
      BR -->|"HTTPS"| V
      V -->|"HTTPS"| U -->|"SQL"| D
      U --> F
      R -->|"SQL"| D
      R --> F
      R -->|"local call"| Q
    end
    DEV -->|"HTTPS"| V
    R -.->|"fallback, HTTPS"| A["Anthropic API<br/>Claude Haiku 5.5"]
```

**Where things are for the demo:**

| Item | Decision |
|---|---|
| Demo host | One team laptop (the presenter's), running everything locally. Other devices on the room network reach it over HTTPS. No public URL. (ADR-16) |
| HTTPS termination | On the laptop. Vite and Uvicorn each run with a local certificate (mkcert or self-signed), so the laptop's browser and the devices on the room network use HTTPS. `COOKIE_SECURE=true` in `backend/.env`. Each device must trust the certificate. The certificate, its private key and its settings stay on the laptop and are not in the repo. Plain-HTTP behavior has not been checked (TC-SEC-05). |
| Database location | Docker container `db` (`postgres:16`) on the laptop, data in the named volume `pgdata`, port 5432 bound locally. |
| Secrets source | `backend/.env` (`DATABASE_URL`, `EMAIL_VERIFICATION_SECRET`, `SESSION_EXPIRE_HOURS`, `COOKIE_SECURE`, `MAX_RECEIPT_MB`) and `temporary-reader/.env` (`RECEIPT_READER_API_KEY`, optional `RECEIPT_READER_MAX_CALLS`). Both git-ignored; only placeholders in `.env.example`. |
| Reader | The demo reader is Qwen3.5-2B Q4_K_M on the laptop's GPU with RapidOCR on the CPU, behind the adapter Cole commits Dec 7 (Requirements CHG-017). It needs no internet or key. The Haiku fallback window (`Start_Receipt_Reader.bat`) needs internet and the key in `temporary-reader/.env`. Both read the database address from `backend/.env` and find pictures under `backend/uploads/receipts` (override `RECEIPT_UPLOAD_DIR`). |
| Scheduled jobs | No scheduler. The operator runs the cleanup and recurring scripts by hand before recording; Mick ran the cleanup Dec 7 (Q-009). |

## 9.2 Environment inventory

| Environment | Purpose | Deployed elements | Data | Configuration and secrets | Owner |
|---|---|---|---|---|---|
| Local development | Build and unit test | Web, API, Docker database, optional reader | `seed.py` or `seed_monthly_report.py` synthetic data | Each developer's `.env`, git-ignored | Each developer |
| Automated test | Backend and reader suites | pytest against database `shared_expense_sprint4_test`; reader with a fake client (no network) | Created by fixtures | Test `DATABASE_URL` only | Xander |
| Demo (presenter laptop) | Recording the demo video for the Dec 11 Zoom presentation | Web (Vite), API, Docker database, reader | `seed_monthly_report.py --refresh` (7 synthetic customers, 3 groups, 262 expenses, 1 admin) | `backend/.env`, `temporary-reader/.env` on that laptop only | Xander (presenter setup), Mick (seed) |
| Backup demo (second team laptop) | Fallback if the presenter laptop fails | Same as demo | Same seed | Its own `.env` files | Cole |
| Shared host | Not built | n/a | n/a | n/a | n/a |

## 9.3 Backup and fallback plan

| Failure while recording the demo video | Response |
|---|---|
| Qwen reader fails | Start the Haiku fallback (`Start_Receipt_Reader.bat`, needs internet and the key). If that fails too, show the `failed` screen as a feature (distinct error), then enter the receipt by hand. Seeded expenses already show confirmed receipts and mini receipts. |
| A device does not trust the laptop's certificate | Use the laptop's own browser, or a device that already trusts the local certificate. |
| Database is damaged or messy | `python seed_monthly_report.py --refresh` rebuilds the demo data in under a minute. A `pg_dump` of the seeded database is taken the morning of the demo and can be restored with `pg_restore`. |
| Presenter laptop fails | Switch to the backup laptop prepared from the README the same morning. |
| Everything fails | Walk through the user guide screenshots (`userguide-images/`), which come from the Selenium run. |

---

# 10 Use case view

Each scenario validates the other views. Evidence is from the Dec 6 run on `c4bbcd2`.

| Scenario | Logical elements | Runtime flow | Deployment nodes | Evidence | Status |
|---|---|---|---|---|---|
| UC-ACC-01, UC-ACC-02 Register and log in | Register and Login pages, `routes/auth`, `core/security`, `sessions` | Validate, hash, store; browser logs in; cookie | Browser, Vite, API, DB | `test_auth`, `forms.test.jsx` | ✅ |
| UC-ACC-03 Manage profile | Settings page, `routes/profile`, file store | Validate, save; email token; photo resize | Browser, API, DB, uploads | `test_profile`, `test_dec6_profile_photo` | ✅ |
| UC-GST-01 Guest redirect | `RequireAuth`, `get_current_user` | 401 → login | Browser, API | `routeGuard.test.jsx`, `test_protected_routes_declare_authentication` | ✅ |
| UC-GRP-01 to UC-GRP-03 Groups, members, events | Group pages, `groups`, `invitations`, `memberships`, `events` | Membership check, balance check on removal | Browser, API, DB | `test_groups`, `test_invitations`, `test_memberships`, `test_events` | ✅ |
| UC-EXP-01, UC-EXP-07 Add expense and autosplit | Add Expense page, `expenses`, `split_calculator` | Flow A | Browser, API, DB | `test_expense_integration`, `test_split_calculator` | ✅ |
| UC-EXP-04 Upload and read | Upload and Status pages, `receipts`, reader process | Flow B, first half | Browser, API, uploads, DB, reader, Anthropic API | `test_receipts`, reader tests | ✅ (fallback reader) |
| UC-EXP-02 Review and assign | Review page, `receipt_items`, `receipt_confirmation` | Flow B, second half | Browser, API, DB | `test_receipt_confirmation`, `receiptReview.test.jsx` | ✅ |
| UC-EXP-03 Delete picture; cleanup | `receipt_management`, `receipt_cleanup` script | Delete with restore on failure; 7-day expiry | API, uploads, DB, operator | `test_receipt_management`, `test_expiry_preserves_records` | ✅ |
| UC-EXP-05 Edit or delete | `expense_mutations`, `receipt_confirmation` | Creator or admin edits; admin deletes; recompute balances | Browser, API, DB | `test_dec6_creator_edit`, `test_it7_financial_consistency` | ✅ |
| UC-EXP-06 Recurring bill | Add Expense, `recurring_expenses` script | One copy per due month | Operator, DB | `test_it8_recurring_api` | ✅ |
| UC-SET-01 Settle up | Balances page, `settlements` | Group lock, bounds check, balance update | Browser, API, DB | `test_settlements`, `settleUp.test.jsx` | ✅ |
| UC-BUD-01 Budgets | Budgets page, `budgets`, `budget_rules` | Append-only revision; whole-month rescoring | Browser, API, DB | `test_it8_budget_api`, `budgets.test.jsx` | ✅ |
| UC-ANL-01 Monthly report | Report page, `analysis` | Range check, aggregate queries | Browser, API, DB | `test_it8_analysis_api`, `report.test.jsx` | ✅ |
| UC-SOC-01, UC-SOC-02 Activity and notifications | Activity page, bell, `activity` | Owner-filtered queries | Browser, API, DB | `test_activity`, `test_it8_notifications` | ✅ |
| UC-ADM-01, UC-ADM-02 Site admin | Admin pages, `admin`, `admin_boundary` | Flow C | Browser, API, DB | `test_admin_boundary` | ✅ |

---

# 11 Data architecture

## 11.1 Data model

*Title: Core data model as implemented in `backend/models.py`, Alembic head `f86a0b3c25d7`. Version 2.0, Dec 6, 2026. Key fields only. Legacy tables kept for migration compatibility (`site_admins`, `admin_access_log`, `itemized_expenses`, `item_and_expense`, `audit_log`) are listed in 11.3.*

```mermaid
erDiagram
    USERS ||--o{ SESSIONS : has
    USERS ||--o{ USER_GROUPS : joins
    GROUPS ||--o{ USER_GROUPS : has
    GROUPS ||--o{ EVENTS : contains
    EVENTS ||--o{ EVENT_MEMBERS : includes
    USERS ||--o{ EVENT_MEMBERS : takes_part
    GROUPS ||--o{ EXPENSES : holds
    EVENTS |o--o{ EXPENSES : tags
    USERS ||--o{ EXPENSES : pays
    EXPENSES ||--o{ EXPENSE_SPLITS : has
    SPLITS ||--o{ EXPENSE_SPLITS : in
    USERS ||--o{ SPLITS : owes
    GROUPS ||--o{ BALANCES : tracks
    GROUPS ||--o{ SETTLEMENTS : records
    GROUPS ||--o{ RECEIPTS : holds
    EXPENSES |o--o| RECEIPTS : from
    RECEIPTS ||--o{ RECEIPT_ITEMS : lists
    ITEMS ||--o{ RECEIPT_ITEMS : in
    ITEMS ||--o{ ITEM_ASSIGNMENTS : shared_by
    USERS ||--o{ ITEM_ASSIGNMENTS : gets
    GROUPS |o--o{ BUDGETS : group_goal
    USERS |o--o{ BUDGETS : personal_goal
    BUDGETS ||--o{ BUDGET_ITEMS : revisions
    USERS ||--o{ ACTIVITY : owns
    ADMIN_USERS ||--o{ ADMIN_SESSIONS : has
    ADMIN_USERS |o--o{ ADMIN_ACCESS_LOGS : actor

    USERS { bigint id PK
            string email UK
            string name
            string password_hash
            string photo_url
            bool notify_flags }
    GROUPS { bigint id PK
             string name
             string group_type "roommate|partner|family|outing" }
    USER_GROUPS { bigint user_id PK
                  bigint group_id PK
                  bool is_admin
                  string invite_status "pending|accepted|declined"
                  numeric split_percentage }
    EXPENSES { bigint id PK
               bigint group_id FK
               bigint event_id FK
               bigint paid_by FK
               bigint created_by FK
               numeric amount "> 0"
               string category
               date due_date
               bool repeats_monthly
               bigint recurrence_source_id }
    BALANCES { bigint group_id FK
               bigint user_1_id FK "< user_2_id"
               bigint user_2_id FK
               bigint indebted_party FK
               numeric debt ">= 0" }
    SETTLEMENTS { bigint id PK
                  bigint paid_by FK
                  bigint recipient FK
                  numeric amount
                  bigint recorded_by FK
                  datetime settlement_time }
    RECEIPTS { bigint id PK
               bigint group_id FK
               bigint expense_id FK
               string file_path
               string status "uploaded|reading|read|failed|confirmed|abandoned"
               string store
               numeric total }
    ITEMS { bigint id PK
            string name
            numeric quantity "> 0"
            numeric unit_price ">= 0"
            numeric line_total "= qty x price" }
    BUDGETS { bigint id PK
              bigint group_id FK "xor user_id"
              bigint user_id FK
              string period "YYYY-MM" }
    BUDGET_ITEMS { bigint id PK
                   string category
                   numeric limit_amount "> 0"
                   date effective_on
                   bool per_person }
    ACTIVITY { bigint id PK
               bigint owner_id FK
               string event_type
               bool is_notification
               bool is_read }
    ADMIN_USERS { bigint id PK
                  string email UK
                  string password_hash
                  bool is_active }
```

## 11.2 Data dictionary and ownership

| Entity or data set | Purpose | Important fields | Owner or access rule | Validation, retention or migration |
|---|---|---|---|---|
| `users` | Customer accounts | email (unique, lowercase), name, password_hash, photo_url, email_verified, pending_email, four notification flags | The customer; API only | Argon2 hash; kept (deletion deferred) |
| `sessions` | Customer sessions | token_hash, expires_at, revoked | System | Expire after 168 h; revoked on logout or password change |
| `groups`, `user_groups` | Groups and membership | group_type; is_admin, invite_status, split_percentage | Accepted members read; admins manage | Check constraints on type and status |
| `events`, `event_members` | Member subsets | name, members | Accepted members | At least one accepted, unique member; cascade with group |
| `expenses` | Shared payments | group, event, payer, creator, amount `NUMERIC(10,2)`, category, due_date, recurrence fields | Accepted members read; creator or admin edits; admin deletes | amount > 0; category trimmed, not `overall`; unique per recurrence source and due date |
| `splits`, `expense_splits` | Each person's share | user, amount | With the expense | Shares sum to the amount |
| `balances` | Net debt per pair per group | user_1_id < user_2_id, indebted_party, debt | Updated only inside locked transactions | debt ≥ 0 |
| `settlements` | Payments made outside the app | payer, recipient, amount, recorded_by, time | Parties and group | ≤ outstanding debt; no undo |
| `receipts` | Uploaded or typed receipts | file_path (private), file_type, size, status, store, location, date, subtotal, tax, tip, fees, discounts, total, expense | Accepted members of the group | Picture: 7 days if unconfirmed, then `abandoned`; kept after confirm until deleted |
| `items`, `receipt_items`, `item_assignments` | Line items and who shares them | quantity, unit_price, line_total, position; share | With the receipt | line_total = quantity × unit_price; share > 0 |
| `budgets`, `budget_items` | Goals and their revisions | owner (group xor user), period, category, limit, effective_on, per_person | Group admin writes group goals; owner writes personal goals | Append-only; limit > 0; period `YYYY-MM` |
| `activity` | Private activity rows and notifications | owner, actor, group, event_type, title, amount, is_notification, is_read | Owner only | Indexed by owner and time |
| `admin_users`, `admin_sessions` | Site admin identity and sessions | email, password_hash, is_active, created_by | Site admins only; never joined to customer tables | At least one active admin |
| `admin_access_logs` | Refused crossings | admin_id, method, path, reason, time | Site admins read the newest 100 | No customer identifiers; no purge in release 1.0 |

**Migrations:** every schema change is an Alembic migration (42 files). The chain has one head, `f86a0b3c25d7`, which merges the two Sprint 8 receipt branches without overwriting money values (conflicting non-null values abort the upgrade). Money columns use `NUMERIC`, never floats. Seeds hash passwords with the shared helper so seeded logins work.

## 11.3 Legacy tables

`site_admins` and `admin_access_log` came from the Dec 2 admin work and are kept so existing databases migrate; the dashboard's denied-attempt count adds both log tables. `itemized_expenses`, `item_and_expense` and `audit_log` are early placeholders that no route writes. None is shown in 11.1.

---

# 12 Interfaces and APIs

## 12.1 Interface catalog

All routes are JSON over HTTPS on the demo laptop (local certificate, ADR-16). "Customer" means a valid customer session cookie; "Admin" means a valid admin session. The authoritative list is OpenAPI at `/openapi.json` and Swagger UI at `/api/docs`.

| Interface ID | Provider and consumer | Purpose | Protocol or format | Authentication | Version or status |
|---|---|---|---|---|---|
| API-01 | API to anyone | Health | `GET /health` | None | ✅ |
| API-02 | API to web client | Register | `POST /auth/register` (201; 409 duplicate; 422 invalid; 429) | None, rate-limited | ✅ |
| API-03 | API to web client | Log in, me, log out | `POST /auth/login` (401 generic; 429), `GET /auth/me`, `POST /auth/logout` | Customer for me | ✅ |
| API-04 | API to web client | Change password | `POST /auth/change-password` | Customer | ✅ |
| API-05 | API to web client | Profile, email change, photo | `GET`/`PATCH /profile`, `POST /profile/email-change`, `/email-change/confirm`, `POST`/`GET`/`DELETE /profile/photo` | Customer; confirm uses a signed token | ✅ |
| API-06 | API to web client | Groups and split default | `GET /groups`, `POST /groups`, `GET /groups/{id}`, `GET`/`PUT /groups/{id}/split-default` | Customer, accepted member | ✅ |
| API-07 | API to web client | Invitations | `POST /groups/{id}/invitations`, `GET /groups/invitations/pending`, `POST /groups/{id}/invitations/accept`, `/decline` | Customer | ✅ |
| API-08 | API to web client | Members | `GET /groups/{id}/members`, `DELETE /groups/{id}/members/{user_id}` (`?confirm=true`) | Customer; admin to remove | ✅ |
| API-09 | API to web client | Events | `POST /events`, `GET /groups/{id}/events` | Customer, member | ✅ |
| API-10 | API to web client | Expenses and balances | `POST /expenses`, `GET /groups/{id}/expenses`, `GET /balances` | Customer, member | ✅ |
| API-11 | API to web client | Edit and delete expense | `PUT /expenses/{id}` (creator or admin; 409 if receipt-linked), `DELETE /expenses/{id}` (admin) | Customer | ✅ |
| API-12 | API to web client | Receipt upload, typed receipt, status | `POST /receipts` (multipart; 413, 422, 429), `POST /receipts/manual`, `GET /receipts/{id}` | Customer, member | ✅ |
| API-13 | API to web client | Review and confirm | `PUT /receipts/{id}/items`, `POST /receipts/{id}/confirm`, `GET`/`PUT /receipts/{id}/confirmed` | Customer, member; creator or admin for `confirmed` | ✅ |
| API-14 | API to web client | Picture and attach | `GET`/`DELETE /receipts/{id}/picture`, `POST /receipts/{id}/attach` | Customer, member | ✅ |
| API-15 | API to web client | Settlements | `POST`/`GET /groups/{id}/settlements` | Customer; party or admin to record | ✅ No undo route |
| API-16 | API to web client | Budgets | `GET /groups/{id}/budgets/{YYYY-MM}`, `PUT .../goals/{category}`, `GET /budgets/me/{YYYY-MM}`, `PUT .../goals/{category}` | Customer; admin for group goals | ✅ |
| API-17 | API to web client | Analysis | `GET /groups/{id}/analysis?start_month&end_month` or `start_date&end_date` | Customer, member | ✅ |
| API-18 | API to web client | Activity and notifications | `GET /activity`, `GET /notifications`, `GET /notifications/unread-count`, `PUT /notifications/read-all`, `PUT /notifications/{id}/read` | Customer, owner only | ✅ |
| API-19 | API to admin pages | Admin session and dashboard | `POST /admin/login`, `GET /admin/me`, `POST /admin/logout`, `GET /admin/summary`, `GET /admin/access-log` | Admin | ✅ |
| API-20 | API to admin callers | Grant and revoke admins | `GET`/`POST /admin/users`, `DELETE /admin/users/{id}` | Admin | ✅ API only |
| API-21 | API to developers | API docs | `GET /api/docs`, `GET /docs`, `GET /openapi.json` | None | ✅ |
| API-22 | Reader to model service | Read a receipt | Anthropic Messages API, streaming (Requirements INT-002) | API key in `temporary-reader/.env` | ✅ Fallback |
| API-23 | Reader to database | Claim and write receipts | SQL through backend models (INT-003) | Backend database credentials | ✅ |
| API-24 | `GET /users` | Removed Dec 2 | n/a | n/a | Removed; 404 and absent from OpenAPI (`test_users_privacy`) |

## 12.2 Contract details

| Contract field | Team entry |
|---|---|
| Endpoint or interface | All API routes |
| Purpose | Customer and admin operations listed in 12.1 |
| Request example | `POST /api/expenses` `{"group_id": 3, "description": "Groceries", "amount": "12.34", "paid_by": 1, "participant_ids": [1,2,3], "split_method": "even"}` |
| Success response | `201` with the expense and its shares; amounts as decimal strings |
| Validation errors | `422` `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}` with the submitted value removed; business-rule errors `409` or `422` with a sentence that names the fix; uploads `413`; rate limit `429` with `Retry-After` |
| Authentication and authorization | Cookie `access_token` (HttpOnly, SameSite=Lax, `Secure` when `COOKIE_SECURE=true`). Customer routes use `get_current_user`, then a membership or role check; admin routes use `require_site_admin`. The admin boundary refuses cross-use and logs it. |
| Compatibility or versioning | Unversioned during the course. Breaking changes are announced at kickoff and the frontend `api/` folder is updated in the same pull request. Receipt requests accept both `discount` and `discounts`. |

---

# 13 Security and privacy

## 13.1 Trust boundaries and threats

Trust boundaries: browser ↔ API, API ↔ database, API ↔ file store, reader ↔ model service, admin ↔ customer routes. Everything that crosses one is validated.

| Threat or misuse case | Affected asset | Architecture control | Verification evidence (Dec 6, `c4bbcd2`) | Owner | Status |
|---|---|---|---|---|---|
| Anonymous caller lists every customer's email (`GET /users`) | Customer emails | Route deleted | `test_users_endpoint_is_removed`, `test_users_endpoint_is_not_in_openapi`; probe `GET /users` → 404 | Lukas | ✅ Closed |
| Weak password accepted by calling the API directly | Accounts | `validate_password_strength` on register, change password and admin grant: 8 characters, a capital, a symbol | `test_change_password_rejects_*`, registration tests; probe weak password → 422 | Lukas | ✅ Closed |
| A new route forgets authentication | All data | Every route declares `get_current_user` or `require_site_admin` except an explicit public list | `test_protected_routes_declare_authentication`; probe `GET /groups`, `GET /admin/summary` without cookie → 401 | Lukas | ✅ Closed |
| Customer reads another group's data by changing an ID | Groups, expenses, receipts, budgets, analysis | Membership check on every group-scoped query | `test_user_cannot_see_another_groups_balances`, `test_get_receipt_requires_accepted_group_membership`, `test_analysis_empty_invalid_and_private`, `test_group_budget_access` | Lukas | ✅ |
| Customer reads another person's activity or notifications | Activity | Owner filter in SQL plus a defensive post-query check | `test_activity_is_private_to_the_people_involved`, `test_expense_activity_and_notifications` | Cole | ✅ |
| Site admin snoops on customers | Privacy | Separate admin tables and sessions; boundary middleware; counts-only summary | `test_every_blocked_admin_path` (403 and log row each way) | Lukas | ✅ |
| Brute-force login or registration spam | Accounts | Rate limit: login 15, admin login 15, register 10 per 60 s per address | `test_limited_routes`; probe: 15 × 401 then 429, `Retry-After: 60` | Lukas | ✅ Closed |
| Upload spam or oversized, disguised or hostile file | Server, disk | Upload rate limit 20 per 60 s; extension and MIME check; JPEG decoded with Pillow and limited to 25 MP; PDF parsed, not encrypted, at least one page; read at most 10 MB + 1 byte; stored privately, never executed or served statically; file removed if the database commit fails | `test_invalid_upload_reports_cause_and_action`, `test_oversize_file_is_rejected_before_persisting`, `test_failed_database_commit_removes_saved_file`, `test_limited_routes` | Lukas | ✅ Closed |
| Password or token echoed in an error | Secrets | Custom 422 handler strips submitted values | `test_validation_does_not_echo_secret` | Lukas | ✅ |
| SQL injection | Database | SQLAlchemy parameterized queries; schema validation | Schema tests | Mick | ✅ |
| Session theft | Sessions | Random token, only its hash stored; HttpOnly; SameSite=Lax; revocation on logout and password change; expiry | `test_auth` session tests | Lukas | ✅ (`Secure` flag only matters on a shared host) |
| Hostile or wrong model output | Balances | Strict schema with extra fields forbidden; arithmetic check; human review before any balance changes | Reader tests, `test_cancel_confirm_saves_nothing` | Cole | ✅ |
| Customer data sent to the model | Privacy | Only the receipt file and a fixed prompt are sent | Code review of `reader.py` | Cole | ✅ |
| Secrets committed | Keys | `.env` files git-ignored; placeholders only in examples | `git grep` before merge | Xander | ✅ |
| Interception on the network | All traffic | TLS on the demo laptop with a local certificate on Vite and Uvicorn; `COOKIE_SECURE=true`; the certificate key stays out of the repo (ADR-16) | Dec 7, team-reported: 4 devices used the app over HTTPS (TC-SEC-05, TC-PER-01) | Team | ✅ Implemented; plain-HTTP check open |

## 13.2 Security and privacy decisions

| Area | Team decision |
|---|---|
| Authentication | Server-side sessions (ADR-09); separate admin sessions (ADR-14); email change by a 30-minute signed token (PyJWT). |
| Password handling | Argon2 via `pwdlib`; complexity enforced on the server; never stored, logged or echoed in plain text. |
| Authorization | Roles: customer, group admin (`user_groups.is_admin`), site admin (`admin_users`). Every group-scoped query checks accepted membership. Edit: creator or group admin. Delete: group admin. |
| Input and output protection | Pydantic on every request; safe 422 handler; React escapes output; upload checks in 13.1; files never served from a public path. |
| Secrets | Environment variables from git-ignored `.env` files on the laptop; rotate the reader key after the course. |
| Logging | Never log passwords, tokens or receipt contents. The admin access log stores actor, method, path, reason and time only. The reader logs token usage per run, not receipt text. |
| Financial data | Synthetic only. No bank credentials, card or account numbers anywhere in the schema. |

## 13.3 OWASP Top 10 (2021) check

The team checked the design against the OWASP Top 10 (open issue answer, Week 10). Evidence runs are in Test Reports sections 2.5 to 2.7.

| OWASP 2021 | Where it applies here | Control | Evidence | Status |
|---|---|---|---|---|
| A01 Broken Access Control | Another group's data; staff reaching customer data | Membership check on every group query; admin boundary; every protected route declares authentication | TC-GRP-07, TC-RCP-09, TC-ADM-03, TC-SEC-06 | ✅ |
| A02 Cryptographic Failures | Passwords, session tokens, traffic | Argon2 hashes; only a hash of the session token is stored; HTTPS with a local certificate on the demo laptop and `COOKIE_SECURE=true` | TC-ACC-12, TC-SEC-05 | ✅ Plain-HTTP check open |
| A03 Injection | SQL, page content | SQLAlchemy parameterized queries, with no raw SQL strings in `backend/app` (searched Dec 7); Pydantic on every request; React escapes output | TC-EXP-03, TC-SEC-07 | ✅ |
| A04 Insecure Design | Money math, AI output | Threat table 13.1; splits computed and checked on the server; a person reviews every AI read before it changes a balance | TC-EXP-05 to TC-EXP-09, TC-RCP-06 | ✅ |
| A05 Security Misconfiguration | Secrets, error bodies, cookies | Git-ignored `.env` files; the 422 handler strips submitted values; HttpOnly and SameSite=Lax cookie | TC-SEC-04, TC-SEC-07 | ✅ |
| A06 Vulnerable and Outdated Components | npm and pip packages | Pinned versions; audits on Dec 7 | `npm audit` found 2 high advisories in react-router 7.18.4, fixed by 7.18.5. `pip-audit` found 46 known vulnerabilities in Pillow 12.3.0, certifi and dnspython, fixed by the bumps in `39babec`. Both audits now report none | ✅ |
| A07 Identification and Authentication Failures | Login and sessions | Server-side password rule; one error for an unknown email or a wrong password; rate limits; session expiry and revocation | TC-ACC-04, TC-ACC-07, TC-ACC-09, TC-ACC-10, TC-SEC-03 | ✅ |
| A08 Software and Data Integrity Failures | Uploads, AI replies, merges | File type and content checks; strict reader schema with extra fields forbidden. No CI pipeline: suites run by hand before each merge | TC-RCP-02, reader tests | ✅ Partial: no CI |
| A09 Security Logging and Monitoring Failures | Refused admin crossings | Admin access log (actor, path, reason, time); error count on the dashboard. No alerting | TC-ADM-03 | ✅ Partial: no alerting |
| A10 Server-Side Request Forgery | The server fetching addresses | The API makes no outbound request from user input; the reader calls only a fixed model API or the local model | Code review | ✅ Not exposed |

---

# 14 Quality attributes

| Quality attribute | Target or scenario | Architecture tactic | Evidence and owner |
|---|---|---|---|
| Performance | NFR-PER-01: 4 devices on the demo laptop with 0 errors; 10-user script with p95 ≤ 1 s reads, ≤ 2 s writes | Indexed foreign keys; one transaction per write; group lock only on writes; compact JSON | `e2e/loadcheck.py` Dec 6: 3,054 requests, 0 errors, p95 344 ms, `POST /expenses` p95 451 ms. Laptop repeat before demo. Xander, Mick |
| Reliability | Reader or model failure never corrupts balances | Separate reader process; status machine; transactions; file cleanup on failed commit | Reader 40 tests; receipt rollback tests. Cole, Lukas |
| Accessibility | NFR-A11Y-01 to 04 | Semantic HTML, labelled controls, `role="alert"` errors, keyboard support | axe scan Dec 7: 0 violations on 21 screens (axe-core 4.14.0, WCAG 2.0 and 2.1 A and AA) after two label fixes in `b484d57`; keyboard and screen-reader pass Dec 7; dialog-inert and focus-ring fixes in `34f4cea`. Cole |
| Responsive design | NFR-CMP-01, 04 | Bootstrap grid, collapsing menu, touch-sized controls | Dec 7: no horizontal scroll on 21 screens at 390 px; the account avatar is fully visible. Cole |
| Maintainability | A new route or table can be added by one owner | Layered backend; one API client folder; migrations with a single-head test | Code review per pull request. Lukas, Mick |
| Testability | Rules testable without the network or a browser | Pure rule modules in `services`; reader fake client; synthetic seeds | 376 + 686 + 40 tests. Xander |
| Observability | "Why did this receipt fail?" and "Is the site up?" | `/health`; receipt status; reader log with repeated-error warnings; admin counts and access log | Demo run-through. Xander |
| Money accuracy | Shares always equal totals | `NUMERIC`, named remainder cents, database check constraints | Split calculator tests. Lukas |

---

# 15 Architecture decisions

## 15.1 Decision index

| ADR ID | Decision title | Status | Date | Owner | Related requirements |
|---|---|---|---|---|---|
| ADR-01 | FastAPI (Python) for the backend | Accepted, implemented | Sep 2026 | Lukas | FR-API-01 |
| ADR-02 | PostgreSQL 16 in Docker, SQLAlchemy 2 + Alembic | Accepted, implemented | Sep 2026 | Mick | NFR-MNT-01 |
| ADR-03 | React with Vite and Bootstrap as the single CSS framework | Accepted, implemented | Sep 2026 | Cole | NFR-MNT-02 |
| ADR-04 | pytest and Vitest instead of unittest | Accepted, implemented (CHG-010) | Oct 29, 2026 | Xander | NFR-QUA-01 |
| ADR-05 | Expense belongs to a group; event is an optional tag | Accepted, implemented | Oct 26, 2026 | Mick | FR-GRP-14 |
| ADR-06 | Categories are validated free text, not a table | Accepted, implemented | Oct 26, 2026 | Mick | FR-BUD-02 |
| ADR-07 | Receipt picture kept until the user deletes it; unconfirmed pictures expire after 7 days | Accepted, implemented (job not scheduled) | Nov 19, 2026 | Mick | BR-RCP-01, BR-RCP-02 |
| ADR-08 | Frontend shrinks receipt images before upload | Replaced by ADR-13 (the reader preprocesses a copy) | Dec 6, 2026 | Cole | FR-EXP-10 |
| ADR-09 | Server-side sessions with a hashed random token | Accepted, implemented | Oct 2026 | Lukas | FR-ACC-07, NFR-SEC-02 |
| ADR-10 | Argon2 password hashing via `pwdlib` | Accepted, implemented | Oct 2026 | Lukas | FR-ACC-05 |
| ADR-11 | Browser-stored group list as a workaround | Replaced by `GET /groups` | Nov 2026 | Lukas, Cole | FR-GRP-16 |
| ADR-12 | Receipt reader model: local Qwen, Claude Haiku 5.5 fallback | Accepted; Qwen is the demo reader, adapter commit due Dec 7 | Dec 6, 2026 | Cole | FR-EXP-13, NFR-PER-02 |
| ADR-13 | Reader runs as a separate polling process, integrated through the database | Accepted, implemented | Nov 21, 2026 | Cole | FR-EXP-13 to FR-EXP-17 |
| ADR-14 | Separate admin identity, sessions and boundary middleware | Accepted, implemented | Dec 2, 2026 | Lukas | FR-ADM-01 to FR-ADM-08 |
| ADR-15 | Process-local fixed-window rate limiter | Accepted, implemented | Dec 4, 2026 | Lukas | NFR-SEC-05 |
| ADR-16 | Final demo on one laptop, HTTPS with a local certificate | Accepted; amended Dec 7 | Dec 6, 2026 | Team | NFR-SEC-01 |

## 15.2 Decision records

**ADR-12: Receipt reader model**

| Field | Content |
|---|---|
| Decision | The target reader is a local Qwen vision model (Qwen3.5-2B Q4_K_M, 4-bit, LoRA-tuned, on the GPU) with RapidOCR on the CPU, behind an adapter. The live demo uses it (Requirements CHG-017). Claude Haiku 5.5 (effort medium, thinking disabled) through `temporary-reader/` is the fallback and the only reader in the repo at `34f4cea`. |
| Status and date | Accepted Dec 6, 2026. Amended Dec 7: Qwen is the demo reader; Cole commits the adapter Dec 7. |
| Context | Receipts must become structured items reliably enough that review is a check, not retyping. The sponsor noted on Oct 30 that a large hosted model costs tokens and suggested OCR. The local model was chosen but not connected by the freeze. |
| Options considered | Hosted LLM only; local Qwen + OCR only; classic OCR with rules; Haiku now with Qwen later. |
| Choice and reason | Haiku now because it works today with a strict output schema; Qwen as the target because it costs nothing per receipt and keeps receipt images on the laptop. |
| Consequences | With Qwen, reading needs no internet or API key; the Haiku fallback does. The adapter must return the same JSON and keep `check_reply`. Accuracy must be measured separately for each model (NFR-PER-02). |
| Owner and reviewers | Cole; reviewed by Lukas, Mick, Xander |
| Related evidence | Reader tests (40), Requirements Q-005, sponsor feedback Oct 30. Cole reported about 47% untuned and 95.7% on his last tuned Qwen run (Dec 7), on his own setup. |

**ADR-13: Reader as a separate polling process**

| Field | Content |
|---|---|
| Decision | A standalone worker polls `receipts` every 2 s, claims one `uploaded` row with `FOR UPDATE SKIP LOCKED`, sets `reading`, reads the file from the upload folder, preprocesses a copy, calls the model, and writes `read` or `failed` only if the row is still `reading`. |
| Status and date | Accepted, implemented Nov 21, 2026 (preprocessing Dec 6). |
| Context | A model call takes seconds and can fail. The upload request must return at once. The team had no message queue. |
| Options considered | Call the model inside the upload request; FastAPI background task; a queue (Redis); a polling worker. |
| Choice and reason | Polling worker: no new infrastructure, survives API restarts, and the database row is the job ticket. |
| Consequences | Up to 2 s extra latency. A crash while `reading` leaves a stuck row (Q-010). The worker imports backend models, so the two must ship together. |
| Owner and reviewers | Cole; Lukas, Mick |
| Related evidence | `worker.py`, reader tests, Flow B |

**ADR-14: Separate admin identity**

| Field | Content |
|---|---|
| Decision | Site admins live in `admin_users` with their own `admin_sessions`. A middleware refuses admin sessions on customer routes and customer sessions on admin routes, and logs each refusal. |
| Status and date | Accepted Dec 2, 2026; grant and revoke added Dec 4. |
| Context | Charter Obj-9: admins see site metrics only, and blocked attempts are logged. |
| Options considered | An `is_site_admin` flag on `users`; a separate table and session. |
| Choice and reason | Separate tables make it structurally impossible for a customer query to return an admin or for an admin session to pass `get_current_user`. |
| Consequences | Two login pages and two session tables. Legacy `site_admins` kept for migration compatibility. |
| Owner and reviewers | Lukas; Mick, Cole |
| Related evidence | `test_admin_boundary` |

**ADR-15: Process-local rate limiter**

| Field | Content |
|---|---|
| Decision | An in-memory 60 s fixed window per client address and path inside the API process. |
| Status and date | Accepted, implemented Dec 4, 2026. |
| Context | NFR-SEC-05 and the Oct 30 finding that login had no limit (BUG-08). |
| Options considered | Redis-backed limiter; reverse-proxy limits; in-process limiter. |
| Choice and reason | In-process: no new service, and the demo runs one worker. |
| Consequences | Counts reset on restart and are not shared across workers. Behind a proxy, Uvicorn must trust forwarded addresses only from that proxy. |
| Owner and reviewers | Lukas; Xander |
| Related evidence | `test_it10_rate_limit`, Dec 6 probe |

**ADR-16: Local single-laptop demo**

| Field | Content |
|---|---|
| Decision | The demo video for the Dec 11 Zoom presentation is recorded on the presenter's laptop, which runs the whole stack, served over HTTPS with a local certificate so other devices on the room network can join, with a second laptop as backup. No public host. |
| Status and date | Accepted Dec 6, 2026. Amended Dec 7: HTTPS on the room network (Requirements CHG-016). |
| Context | No hosting was provisioned; the sponsor brief does not require a public URL; the final presentation is on Zoom on Dec 11 with a recorded demo video (Requirements CHG-018). |
| Options considered | Cloud VM with TLS; platform host; local laptop. |
| Choice and reason | Local: no cost, no new failure points, and the same setup the team has tested all semester. |
| Consequences | HTTPS is exercised on the laptop (NFR-SEC-01); each device must trust the local certificate. With the Qwen reader, reading works offline; only the Haiku fallback needs internet. |
| Owner and reviewers | Team |
| Related evidence | Section 9 |

**ADR-05, ADR-09 and ADR-04** keep their original records: an event is a tag on a group expense, not a second ledger (implemented with `expenses.event_id`); sessions are a random token whose hash is looked up per request so logout really ends them; pytest and Vitest are the test tools and the exception is recorded in Requirements CHG-010.

---

# 16 Traceability and risks

## 16.1 Architecture traceability

| Requirement or quality ID | Architecture element or decision | Verification evidence | Implementation status |
|---|---|---|---|
| FR-ACC-01 to FR-ACC-18, UC-GST-01 | `auth`, `profile`, `security`, `sessions`, `RequireAuth`; ADR-09, ADR-10 | `test_auth`, `test_profile`, `test_dec6_profile_photo`, frontend auth tests | Implemented (FR-ACC-11 deferred) |
| FR-GRP-01 to FR-GRP-16 | `groups`, `invitations`, `memberships`, `events`; ADR-05 | `test_groups`, `test_invitations`, `test_memberships`, `test_events` | Implemented |
| FR-EXP-01 to FR-EXP-06, FR-SPL-01 to FR-SPL-12 | `expenses`, `expense_mutations`, `split_calculator`, `expense_persistence`, recurring services | `test_split_calculator`, `test_expense_integration`, `test_it8_recurring_api`, `test_dec6_creator_edit` | Implemented |
| FR-EXP-10 to FR-EXP-17 | `receipts`, file store, reader process; ADR-12, ADR-13 | `test_receipts`, reader tests | Implemented with the fallback reader |
| FR-EXP-20 to FR-EXP-34 | `receipt_items`, `receipt_confirmation`, `receipt_management`, `receipt_cleanup`; ADR-07 | `test_receipt_confirmation`, `test_receipt_management`, `test_it10_final_hardening` | Implemented (cleanup not scheduled) |
| FR-SPL-13 to FR-SPL-17 | `settlements` | `test_settlements` | Implemented |
| FR-BUD-01 to FR-BUD-06 | `budgets`, `budget_rules` | `test_it8_budget_api` | Implemented |
| FR-ANL-01 to FR-ANL-05 | `analysis`, `analysis_rules` | `test_it8_analysis_api` | Implemented |
| FR-SOC-01, FR-SOC-02 | `activity` | `test_activity`, `test_it8_notifications` | Implemented |
| FR-ADM-01 to FR-ADM-08 | `admin`, `admin_boundary`; ADR-14 | `test_admin_boundary` | Implemented (grant and revoke API only) |
| NFR-SEC-01 to NFR-SEC-08 | Section 13; ADR-15, ADR-16 | Section 13.1 evidence column | Implemented; HTTPS on the demo laptop (plain-HTTP check open) |
| NFR-PER-01 | API and database | Dec 6 load script; Dec 7 run with 4 devices on the demo laptop | Pass |
| NFR-PER-02 | Reader | Cole's tuned Qwen run, Dec 7 | 95.7% outside the app; in-app run open |
| NFR-A11Y-01 to NFR-A11Y-04, NFR-CMP | Web client | axe scan, Selenium | Partial |

## 16.2 Architecture risks and open questions

| ID | Risk or question | Why it matters | Validation or response | Owner | Target date | Status |
|---|---|---|---|---|---|---|
| AR-01 | Model output is wrong or inconsistent | Wrong items reach review | Strict schema, retry, mandatory review, 15-receipt accuracy run | Cole, Xander | Dec 7 (adapter commit) | Open. Cole's tuned run reached 95.7%; re-measure from the repo once the adapter is in; the Haiku fallback is not measured |
| AR-02 | A new route ships without an authorization check | Data leak | `test_protected_routes_declare_authentication`; `GET /users` removed | Lukas | Dec 4 | Closed |
| AR-03 | Rounding errors in splits | Balances drift | `NUMERIC`, remainder rule, tests | Lukas | Oct 23 | Closed |
| AR-04 | Schema changes break other modules | Broken migrations | Single-head test; merge revision `f86a0b3c25d7` | Mick | Dec 4 | Closed |
| AR-05 | No hosting decision | Demo cannot run | ADR-16 local laptop with backup | Team | Dec 6 | Closed |
| AR-06 | Password rule enforced only in the browser | Weak passwords via API | Server rule and tests | Lukas | Nov 6 | Closed |
| AR-07 | Group list kept in browser storage | Wrong list on a second device | `GET /groups` | Lukas, Cole | Nov 24 | Closed |
| AR-08 | Receipt stuck in `reading` after a reader crash | Customer waits forever | Explicit timeout and recovery (Q-010); manual reset meanwhile | Cole | After Dec 7 | Open |
| AR-09 | Cleanup and recurring jobs not scheduled | Old pictures linger; bills not added | Run by hand before recording; Mick ran the cleanup Dec 7 (Q-009) | Mick | Dec 7 | Mitigated |
| AR-10 | The Haiku fallback needs internet and an API key | Fallback reading fails live | Qwen runs offline on the laptop; manual-entry fallback; seeded confirmed receipts | Cole | Dec 7 | Mitigated |
| AR-11 | The Qwen adapter is committed Dec 7, just before the demo video | Untested code in the video | Reader tests and one live receipt on the laptop before recording; Haiku fallback ready | Cole | Dec 7 | Open |
| AR-12 | A demo device does not trust the laptop's certificate | That device cannot open the app | Install the local certificate authority on the demo devices beforehand; use the laptop's own browser | Xander | Dec 7 | Open |

---

# 17 Architecture evolution

Xander maintains this document and reviews it at every sprint close-out and whenever a component, interface, table, deployment approach, security boundary or significant decision changes. The owner of the changed part (Cole, Lukas or Mick) confirms the update in the same pull request. Significant decisions get an ADR. Traceability is updated after the related tests pass. Every version states the commit it describes; version 2.0 describes `c4bbcd2`.

## 17.1 Diagram rules

- [x] Each diagram has a title, version or date, purpose and legend where needed.
- [x] Arrows are labelled with the interaction or protocol.
- [x] Component names match source folders, interfaces and tables.
- [x] One diagram answers one question.
- [x] Proposed elements are dashed or marked 🔵; implemented elements are solid or ✅.
- [x] No screenshots of code are used as diagrams; diagrams are Mermaid so they render on GitHub and change by pull request.

---

# 18 Review and submission

## 18.1 Review decisions

| Reviewer | Role | Decision | Conditions or comments | Date |
|---|---|---|---|---|
| Colton "Cole" Hanson | Frontend and reader owner | Approve | Sections 4, 6, 7 Flow B, 9 and ADR-12, ADR-13 | Dec 6, 2026 |
| Mick Leinbach | Database owner | Approve | Sections 11 and 12 data contracts; Q-009 cleanup run before the demo | Dec 6, 2026 |
| Lukas Viskovic | Backend owner | Approve | Sections 6.2, 7, 12, 13 and ADR-14, ADR-15 | Dec 6, 2026 |
| Xander McKie | Architecture document owner | Team acceptance | Baseline `c4bbcd2` recorded; status changed from Draft to Approved | Dec 6, 2026 |
| Xander McKie | Architecture document owner | Update 2.1 | `34f4cea` merged (web-client accessibility fixes only, no view changes); Dec 7 results recorded | Dec 7, 2026 |
| Xander McKie | Architecture document owner | Update 2.2 | HTTPS on the laptop and Qwen as the demo reader recorded (ADR-12, ADR-16, section 9) | Dec 7, 2026 |
| Xander McKie | Architecture document owner | Update 2.3 | OWASP Top 10 check (13.3), Dec 7 scan evidence, Dec 11 Zoom presentation recorded | Dec 7, 2026 |
| Commerce Bank mentors | Sponsor | Pending | Final presentation | Dec 11, 2026 |
| Shah, Syed Jawad Hussain | Instructor | Pending | Final submission | Dec 7, 2026 |

## 18.2 Final submission checklist

- [x] Architecture drivers come from real use cases, nonfunctional requirements, constraints and risks.
- [x] The document includes context, logical, runtime, development, deployment and use case views.
- [x] Diagrams use readable labels and names that agree with the implementation at `34f4cea`.
- [x] The data model protects ownership boundaries and prohibits real financial or card data.
- [x] Interfaces describe authentication, authorization, validation, success and error behavior.
- [x] Security, secrets, logging, accessibility, reliability, performance, maintainability and testability are addressed.
- [x] Major decisions include alternatives, rationale, consequences, owner and date.
- [x] Architecture claims link to requirements and verification evidence.
- [x] Proposed and implemented elements are clearly distinguished.
- [x] All template prompts and unused example rows have been removed.
- [x] Team name confirmed: LCMX Inc.
- [x] Demo host, TLS position, database location, secrets source and fallback plan decided (section 9).
- [x] Reviews by the frontend, backend and database owners recorded (section 18.1).
