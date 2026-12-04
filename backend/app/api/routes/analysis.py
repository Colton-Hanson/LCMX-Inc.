"""Authenticated monthly spending totals for a group, by category.

Range is inclusive of each named month; max 12 calendar months. Zero-data
periods return zero totals, not 404. All values are decimal strings to avoid
floating-point money errors.
"""
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal
import re

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.memberships import require_group_membership
from app.db.session import get_db
from models import Expense, User

router = APIRouter(tags=["Analysis"])
MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def months_in_range(start: str, end: str) -> list[str]:
    """Validate ISO YYYY-MM months, return inclusive sequence (1..12 months)."""
    if not MONTH_RE.fullmatch(start) or not MONTH_RE.fullmatch(end):
        raise ValueError("Months must use YYYY-MM format.")
    sy, sm = map(int, start.split("-"))
    ey, em = map(int, end.split("-"))
    length = (ey - sy) * 12 + em - sm + 1
    if not 1 <= length <= 12:
        raise ValueError("Date range must contain between 1 and 12 months.")
    return [f"{(sy * 12 + sm - 1 + i) // 12:04d}-{(sy * 12 + sm - 1 + i) % 12 + 1:02d}" for i in range(length)]


@router.get("/groups/{group_id}/analysis")
def group_analysis(
    group_id: int,
    start_month: str = Query(..., description="First month (YYYY-MM)"),
    end_month: str | None = Query(None, description="Last month (YYYY-MM), inclusive"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_group_membership(group_id, current_user, db)
    try:
        months = months_in_range(start_month, end_month or start_month)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    start_year, start_num = map(int, months[0].split("-"))
    end_year, end_num = map(int, months[-1].split("-"))
    last_next_year = end_year + (end_num == 12)
    last_next_month = 1 if end_num == 12 else end_num + 1

    rows = (
        db.query(Expense.created_at, Expense.category, Expense.amount)
        .filter(
            Expense.group_id == group_id,
            Expense.created_at >= datetime(start_year, start_num, 1, tzinfo=timezone.utc),
            Expense.created_at < datetime(last_next_year, last_next_month, 1, tzinfo=timezone.utc),
        )
        .all()
    )
    monthly = {month: defaultdict(lambda: Decimal("0.00")) for month in months}
    category_totals = defaultdict(lambda: Decimal("0.00"))
    for timestamp, category, amount in rows:
        stamp = timestamp.astimezone(timezone.utc) if timestamp.tzinfo else timestamp
        month = stamp.strftime("%Y-%m")
        label = category or "uncategorized"
        monthly[month][label] += Decimal(amount)
        category_totals[label] += Decimal(amount)

    return {
        "group_id": group_id,
        "start_month": months[0],
        "end_month": months[-1],
        "total": str(sum(category_totals.values(), Decimal("0.00"))),
        "category_totals": {name: str(value) for name, value in sorted(category_totals.items())},
        "months": [
            {
                "month": month,
                "total": str(sum(monthly[month].values(), Decimal("0.00"))),
                "category_totals": {name: str(value) for name, value in sorted(monthly[month].items())},
            }
            for month in months
        ],
    }
