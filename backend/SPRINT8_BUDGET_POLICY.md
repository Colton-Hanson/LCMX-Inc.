# Sprint 8 budget implementation — interim edit policy (OI-09 / OI-12)

Scope: **one budget container per group per UTC calendar month**. Goals may be
set independently for `overall` and any valid custom category (1–30 characters).
Only accepted group admins can add or edit goals; all accepted group members
can view them. Categories follow the expense category constraint.

- `PUT /groups/{group_id}/budgets/{YYYY-MM}/goals/{category}` accepts JSON
  `{ "limit_amount": "100.00", "effective_on": "2026-12-04" }`.
- `GET /groups/{group_id}/budgets/{YYYY-MM}?as_of=2026-12-04` returns goals,
  month-to-date gross spending, and goal version history. `as_of` is optional.
- First goal for a category can take effect earlier in the named month; later
  edits **must be effective today or in the future** (UTC) and cannot reuse an
  existing effective date. Revisions are append-only to preserve prior values.
- The revision active on `as_of` is the latest one with `effective_on` on or
  before that day. Its progress measures spending from the first of the month
  through `as_of`, including days before the edit. A mid-month change therefore
  rescores the whole month (OI-12). The JSON key remains
  `spent_since_effective_on` so existing screens keep one field.
  `spent_this_month` is the same window with no category filter. Planned future
  revisions appear in `history` but are not active until their effective date.
- Expenses are always allowed even if spending is above a goal. Budget writes
  do not change existing expense or balance records.

OI-12 is closed: the team chose whole-month rescoring. The effective date still
selects which saved limit is active. It does not start the spending window.

Schema uses the existing placeholder `budgets`/`budget_items` tables, expanded
by `e2b7a4c19d20`. Migration fails safely if placeholder tables have rows;
those rows need explicit data migration. Do not alter earlier published
migration files. Both development and test databases need the new revision.

## Personal and per-person goals

`GET /budgets/me/{YYYY-MM}` and `PUT /budgets/me/{YYYY-MM}/goals/{category}`
operate only on the authenticated user's goals. Personal spending sums the
user's own assigned expense shares in currently accepted groups, not cash
paid on behalf of other people. The same goal edit rules apply.

For group goals, optionally send `"per_person": true` in the PUT body.
The goal limit applies to each current accepted member's allocated shares;
`member_progress` reports each member's progress and `total_limit_amount`
is the limit multiplied by the number of current members. The top-level
progress is combined; the per-member flags show individual overruns. The
default `per_person: false` preserves existing gross group spending behavior.
`overall` is reserved for the overall goal; custom category names are normalized
to lowercase and whitespace, limited to 30 characters.
