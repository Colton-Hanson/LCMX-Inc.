# Sprint 8 — Backend / database integration contract (proposal)

> Historical proposal — superseded by [SPRINT8_BACKEND_HANDOFF.md](SPRINT8_BACKEND_HANDOFF.md). The implementation and current tests are described there; do not use this proposal as the current API or migration specification.

This is a coordination checklist, **not** a migration or a final schema specification. No database models, Alembic revisions, or endpoints are created by this patch. Mick's database design remains the source of truth; resolve the naming and ownership of tables/queries before wiring these helpers into routes.

## 1. Categories, budgets, and goals

Backend will need:
- A category identity/name with clear ownership (personal vs group), and a category association on both manually created and receipt-confirmed expenses.
- A budget goal, its owner/group scope, category if applicable, amount in exact decimal currency, period, and effective date or version information.
- Queries to retrieve the goal applicable to a given period and spending totals for that same scope.

**Still open (OI-09):** whether a mid-month goal edit applies retroactively or only going forward. Avoid choosing a persistence model that silently forces either policy. Exceeding a budget must only produce a warning/progress state; **never reject an expense**.

## 2. Monthly analysis

Backend will need aggregated spending by month, category, group/user scope and payer as required by the product screens. Define which date controls analysis (expense creation vs purchase date), how receipt tax/tip/discounts are represented, and whether deleted expenses remain excluded. The API must validate month/date ranges of at most 12 months, and return an empty result safely.

The current `app/services/analysis_rules.py` is a pure calculation/validation layer, not a database query implementation.

## 3. Recurring bills

Backend will need a recurring template or equivalent columns containing original billing day, next due date, active state, group, payer, participants/split settings, and any category/event associations. The job must generate each monthly occurrence through the same expense validation/persistence and balance logic as manual entries.

**Idempotency:** persist a unique identifier for each `(recurrence template, scheduled month)` so retries/concurrent workers cannot create duplicate expenses. The pure date logic in `app/services/recurrence_rules.py` cannot guarantee this by itself. Decide the behavior when an original billing day (29–31) does not exist in a month.

## 4. Activity and notifications

Backend will need activity entries recording event kind, actor, relevant group/object, timestamp, and the minimal non-sensitive data required to render a feed. Notifications need a recipient, reference to the activity, read state/time and creation time. Index queries by recipient and unread status.

Transaction boundary: record each activity/notification with its underlying expense, receipt, settlement, or membership mutation so events are not lost or emitted for failed operations. Recipients must be determined from authorized involved users and respect their profile `notify_*` preferences; activity history and notification delivery are separate concepts. The feed/read endpoints must filter by the authenticated recipient, never by caller-supplied user ID.

## 5. Admin authentication and audit

Backend will need an `admin_users` identity/credential representation, a separate admin session store (or clearly separated session type), and an append-only authorization/audit log. Agree on initial admin provisioning and rules for granting/revoking admin without removing the final active admin.

The normal user session must not authorize admin routes. Admin login failure messages must not reveal account existence. Admin capabilities are limited to approved aggregate/operational data; access to an individual's private user, financial, or receipt data is prohibited and denied attempts must be logged. Logging denial must succeed reliably without disclosing the targeted private data. No real admin login/routes are implemented yet.

## Integration sequence

1. Review Mick's actual tables/queries and decide outstanding policy questions.
2. Add SQLAlchemy mappings and persistence adapters using those tables without rewriting the pure rules.
3. Add authenticated API routes and perform changes within appropriate database transactions.
4. Turn the six deliberately skipped `tests/test_sprint8_pending.py` cases into real integration tests, alongside new permissions, rollback, and idempotency tests.
5. Run the full PostgreSQL test suite and browser integration tests before merging.
