"""Authenticated monthly spending totals for a group, by category.

Range is inclusive of each named month; max 12 calendar months. Zero-data
periods return zero totals, not 404. All values are decimal strings to avoid
floating-point money errors.
"""
from collections import defaultdict
from calendar import monthrange
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
import re

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.memberships import require_group_membership
from app.db.session import get_db
from app.services.analysis_rules import validate_date_range
from models import Expense, ExpenseSplit, Receipt, Split, User, UserGroup

router = APIRouter(tags=["Analysis"])
MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def months_in_range(start: str, end: str) -> list[str]:
    """Validate ISO YYYY-MM months, return inclusive sequence (1..12 months)."""
    if not MONTH_RE.fullmatch(start) or not MONTH_RE.fullmatch(end):
        raise ValueError("Months must use YYYY-MM format.")
    sy, sm = map(int, start.split("-"))
    ey, em = map(int, end.split("-"))
    length = (ey - sy) * 12 + em - sm + 1
    if not (1 <= sy <= 9998 and 1 <= ey <= 9998):
        raise ValueError("Year must be between 0001 and 9998.")
    if not 1 <= length <= 12:
        raise ValueError("Date range must contain between 1 and 12 months.")
    return [f"{(sy * 12 + sm - 1 + i) // 12:04d}-{(sy * 12 + sm - 1 + i) % 12 + 1:02d}" for i in range(length)]


ZERO = Decimal("0.00")


def analysis_dates(start_month, end_month, start_date, end_date):
    """Accept either whole months or inclusive calendar dates, never both."""
    if start_date is not None or end_date is not None:
        if start_month is not None or end_month is not None or start_date is None or end_date is None:
            raise ValueError("Provide both start_date and end_date, or a month range.")
        validate_date_range(start_date, end_date)
        months = months_in_range(start_date.isoformat()[:7], end_date.isoformat()[:7])
        return start_date, end_date, months
    if start_month is None:
        raise ValueError("Provide start_month or both start_date and end_date.")
    months = months_in_range(start_month, end_month or start_month)
    sy, sm = map(int, months[0].split("-"))
    ey, em = map(int, months[-1].split("-"))
    return date(sy, sm, 1), date(ey, em, monthrange(ey, em)[1]), months


def money_string(amount):
    return str(Decimal(amount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def percentage(amount, total):
    return money_string(Decimal(amount) * 100 / total) if total else None


@router.get("/groups/{group_id}/analysis")
def group_analysis(
    group_id: int,
    start_month: str | None = Query(None, description="First month (YYYY-MM)"),
    end_month: str | None = Query(None, description="Last month (YYYY-MM), inclusive"),
    start_date: date | None = Query(None, description="First date (YYYY-MM-DD), inclusive"),
    end_date: date | None = Query(None, description="Last date (YYYY-MM-DD), inclusive"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_group_membership(group_id, current_user, db)
    try:
        first, last, months = analysis_dates(start_month, end_month, start_date, end_date)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    # Match budgeting's UTC ledger creation dates, not the receipt's purchase date.
    scope = (
        Expense.group_id == group_id,
        Expense.created_at >= datetime.combine(first, time.min, tzinfo=timezone.utc),
        Expense.created_at < datetime.combine(last + timedelta(days=1), time.min, tzinfo=timezone.utc),
    )
    rows = db.query(Expense.created_at, Expense.category, Expense.amount, Expense.paid_by).filter(*scope).all()
    monthly = {month: defaultdict(lambda: ZERO) for month in months}
    category_totals = defaultdict(lambda: ZERO)
    paid = defaultdict(lambda: ZERO)
    for timestamp, category, amount, payer in rows:
        stamp = timestamp.astimezone(timezone.utc) if timestamp.tzinfo else timestamp
        month = stamp.strftime("%Y-%m")
        label = category or "uncategorized"
        monthly[month][label] += Decimal(amount)
        category_totals[label] += Decimal(amount)
        paid[payer] += Decimal(amount)
    total = sum(category_totals.values(), ZERO)

    # Shares are separate from who paid. Never join splits into the gross total.
    shares = dict(db.query(Split.user_id, func.sum(Split.amount))
                  .join(ExpenseSplit, ExpenseSplit.split_id == Split.id)
                  .join(Expense, Expense.id == ExpenseSplit.expense_id)
                  .filter(*scope).group_by(Split.user_id).all())
    members = db.query(UserGroup).filter(UserGroup.group_id == group_id,
                                       UserGroup.invite_status == "accepted").all()
    configured = {m.user_id: m.split_percentage for m in members}
    if configured and all(v is None for v in configured.values()):
        configured = {uid: Decimal(100) / len(configured) for uid in configured}
    elif any(v is None for v in configured.values()) or sum(configured.values(), ZERO) != 100:
        # An incomplete default is not a valid configured split.
        configured = {}
    member_ids = set(paid) | set(shares) | {m.user_id for m in members}
    names = dict(db.query(User.id, User.name).filter(User.id.in_(member_ids)).all())
    member_metrics = [
        {"user_id": uid, "name": names.get(uid),
         "paid_amount": money_string(paid[uid]),
         "share_amount": money_string(shares.get(uid) or ZERO),
         "paid_percentage": percentage(paid[uid], total),
         "share_percentage": percentage(shares.get(uid) or ZERO, total),
         "configured_percentage": money_string(configured[uid]) if uid in configured else None}
        for uid in sorted(member_ids)
    ]

    # Confirmed, linked receipts only. One visit per ledger expense, no OCR drafts.
    receipts = (db.query(Receipt.store, Expense.id, Expense.amount)
                .join(Expense, Expense.id == Receipt.expense_id)
                .filter(*scope, Receipt.group_id == group_id,
                        Receipt.status == "confirmed", Receipt.store.isnot(None))
                .order_by(Receipt.id).all())
    stores = {}
    seen = set()
    for store, expense_id, amount in receipts:
        label = store.strip()
        if not label or expense_id in seen:
            continue
        seen.add(expense_id)
        entry = stores.setdefault(label.casefold(), {"store": label, "visits": 0, "total": ZERO})
        entry["visits"] += 1
        entry["total"] += Decimal(amount)
    store_metrics = [
        {"store": entry["store"], "visits": entry["visits"],
         "total": money_string(entry["total"]),
         "average_spend": money_string(entry["total"] / entry["visits"])}
        for _, entry in sorted(stores.items())
    ]

    return {
        "group_id": group_id,
        "start_month": months[0],
        "end_month": months[-1],
        "start_date": first.isoformat(),
        "end_date": last.isoformat(),
        "expense_count": len(rows),
        "total": str(total),
        "category_totals": {name: str(value) for name, value in sorted(category_totals.items())},
        "months": [
            {
                "month": month,
                "total": str(sum(monthly[month].values(), ZERO)),
                "category_totals": {name: str(value) for name, value in sorted(monthly[month].items())},
            }
            for month in months
        ],
        "member_metrics": member_metrics,
        "store_metrics": store_metrics,
    }
