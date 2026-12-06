"""Group monthly budget goals.

Edits are append-only with an explicit effective day, and a later edit cannot
use a past day. The revision active on as_of is the latest one on or before
that day. Its progress counts every expense in the month through as_of, so a
mid-month edit rescores the whole month (OI-12). The response field is still
named spent_since_effective_on so existing screens keep reading one key.
Budgets never block expense creation. Month boundaries use UTC.
"""
from calendar import monthrange
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.analysis import months_in_range
from app.api.routes.memberships import require_group_membership
from app.db.session import get_db
from app.schemas.expenses import normalize_category
from app.services.budget_rules import BudgetRuleError, goal_progress, money, validate_goal_effective_date
from models import Budget, BudgetItem, Expense, ExpenseSplit, Group, Split, User, UserGroup

router = APIRouter(tags=["Budgets"])
ZERO = Decimal("0.00")


class GoalChange(BaseModel):
    limit_amount: Decimal
    effective_on: date
    per_person: bool = False

    @field_validator("limit_amount", mode="before")
    @classmethod
    def validate_limit(cls, value):
        try:
            amount = money(value)
        except BudgetRuleError as exc:
            raise ValueError(str(exc)) from exc
        if amount > Decimal("99999999.99"):
            raise ValueError("Goal amount is too large.")
        return amount


def bounds(period: str):
    try:
        if months_in_range(period, period) != [period]:
            raise ValueError("Invalid month.")
        year, month = map(int, period.split("-"))
        first = date(year, month, 1)
        last = date(year, month, monthrange(year, month)[1])
        return first, last
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Month must use YYYY-MM.") from exc


def _category(value: str):
    try:
        return normalize_category(value, allow_overall=True)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


def _snapshot(group_id: int | None, period: str, as_of: date, db: Session, *, user_id: int | None = None):
    first, last = bounds(period)
    if not first <= as_of <= last:
        raise HTTPException(status_code=422, detail="as_of must be in the requested month.")

    budget = db.query(Budget).filter(Budget.group_id == group_id, Budget.user_id == user_id, Budget.period == period).one_or_none()
    revisions = (
        db.query(BudgetItem)
        .filter(BudgetItem.budget_id == budget.id)
        .order_by(BudgetItem.category, BudgetItem.effective_on, BudgetItem.id)
        .all()
        if budget is not None else []
    )

    # Read once; never use amounts owed/splits to measure gross group spending.
    start_dt = datetime.combine(first, datetime.min.time(), tzinfo=timezone.utc)
    end_dt = datetime.combine(last + timedelta(days=1), datetime.min.time(), tzinfo=timezone.utc)
    date_filter = (Expense.created_at >= start_dt, Expense.created_at < end_dt)
    shares_query = (db.query(Expense.created_at, Expense.category, Split.amount, Split.user_id)
                    .join(ExpenseSplit, ExpenseSplit.expense_id == Expense.id)
                    .join(Split, Split.id == ExpenseSplit.split_id)
                    .filter(*date_filter))
    if user_id is not None:
        # Personal spending is the user's own allocated shares, not total paid.
        shares_query = shares_query.join(UserGroup, (UserGroup.group_id == Expense.group_id) &
                                          (UserGroup.user_id == Split.user_id)).filter(
            Split.user_id == user_id, UserGroup.invite_status == "accepted")
        share_rows = shares_query.all()
        rows = [(stamp, category, amount) for stamp, category, amount, _ in share_rows]
    else:
        rows = db.query(Expense.created_at, Expense.category, Expense.amount).filter(
            Expense.group_id == group_id, *date_filter).all()
        share_rows = (shares_query.filter(Expense.group_id == group_id).all()
                      if any(rev.per_person for rev in revisions) else [])
    month_spent = ZERO
    active_rows = []
    for created_at, category, amount in rows:
        created_day = created_at.astimezone(timezone.utc).date() if created_at.tzinfo else created_at.date()
        if created_day <= as_of:
            month_spent += Decimal(amount)
            active_rows.append((created_day, category, Decimal(amount)))

    current = {}
    history = []
    for revision in revisions:
        history.append({
            "category": revision.category,
            "limit_amount": str(revision.limit_amount),
            "effective_on": revision.effective_on.isoformat(),
            "per_person": revision.per_person,
        })
        if revision.effective_on <= as_of:
            current[revision.category] = revision

    goals = {}
    for category, revision in sorted(current.items()):
        # Whole month through as_of, not from effective_on. The key name below
        # stays spent_since_effective_on so the report and budget screens do
        # not need a second field.
        relevant = sum((amount for day, label, amount in active_rows
                        if category == "overall" or label == category), ZERO)
        progress = goal_progress(goal=revision.limit_amount, spent=relevant)
        member_progress = {}
        if revision.per_person and group_id is not None:
            member_ids = {uid for (uid,) in db.query(UserGroup.user_id).filter(
                UserGroup.group_id == group_id, UserGroup.invite_status == "accepted").all()}
            totals = {uid: ZERO for uid in member_ids}
            for stamp, label, amount, uid in share_rows:
                day = stamp.astimezone(timezone.utc).date() if stamp.tzinfo else stamp.date()
                if uid in totals and day <= as_of and (category == "overall" or label == category):
                    totals[uid] += Decimal(amount)
            for uid, spent in sorted(totals.items()):
                result = goal_progress(goal=revision.limit_amount, spent=spent)
                member_progress[str(uid)] = {
                    "spent_since_effective_on": str(result["spent"]),
                    "remaining": str(result["remaining"]),
                    "percent_used": str(result["percent_used"]),
                    "over_budget": result["over_budget"],
                }
            # Summary for per-person goals is the combined current-member target.
            if totals:
                progress = goal_progress(goal=revision.limit_amount * len(totals), spent=sum(totals.values(), ZERO))
        goals[category] = {
            "per_person": revision.per_person,
            "member_progress": member_progress,
            "limit_amount": str(revision.limit_amount),
            "total_limit_amount": str(progress["goal"]),
            "effective_on": revision.effective_on.isoformat(),
            "spent_since_effective_on": str(progress["spent"]),
            "remaining": str(progress["remaining"]),
            "percent_used": str(progress["percent_used"]),
            "over_budget": progress["over_budget"],
        }

    return {
        "group_id": group_id,
        "user_id": user_id,
        "month": period,
        "as_of": as_of.isoformat(),
        "spent_this_month": str(month_spent),
        "goals": goals,
        "history": history,
    }


@router.get("/groups/{group_id}/budgets/{period}")
def get_budget(
    group_id: int,
    period: str,
    as_of: date | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    require_group_membership(group_id, current_user, db)
    first, last = bounds(period)
    today = datetime.now(timezone.utc).date()
    day = as_of if as_of is not None else max(first, min(today, last))
    return _snapshot(group_id, period, day, db)


@router.put("/groups/{group_id}/budgets/{period}/goals/{category}", status_code=200)
def set_goal(
    group_id: int,
    period: str,
    category: str,
    change: GoalChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = require_group_membership(group_id, current_user, db)
    if not membership.is_admin:
        raise HTTPException(status_code=403, detail="Only group administrators can set budget goals.")
    return _set_goal(group_id, None, period, category, change, current_user, db)


def _set_goal(group_id, user_id, period, category, change, current_user, db):
    if user_id is not None and change.per_person:
        raise HTTPException(status_code=422, detail="Per-person mode applies only to group budgets.")
    category = _category(category)
    first, last = bounds(period)
    try:
        validate_goal_effective_date(change.effective_on, month_start=first, month_end=last)
    except BudgetRuleError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        # Serialize budget writes for a group to avoid racing on first-create.
        if group_id is not None:
            db.query(Group).filter(Group.id == group_id).with_for_update().one()
        else:
            db.query(User).filter(User.id == user_id).with_for_update().one()
        budget = db.query(Budget).filter(Budget.group_id == group_id, Budget.user_id == user_id, Budget.period == period).one_or_none()
        previous = (
            db.query(BudgetItem.id)
            .filter(BudgetItem.budget_id == budget.id, BudgetItem.category == category)
            .first()
            if budget is not None else None
        )
        if previous and change.effective_on < datetime.now(timezone.utc).date():
            raise HTTPException(status_code=422, detail="Budget edits cannot take effect in the past.")
        if budget is not None and db.query(BudgetItem.id).filter(
            BudgetItem.budget_id == budget.id,
            BudgetItem.category == category,
            BudgetItem.effective_on == change.effective_on,
        ).first():
            raise HTTPException(status_code=409, detail="A goal revision already exists on that date.")
        if budget is None:
            budget = Budget(group_id=group_id, user_id=user_id, period=period, created_by=current_user.id)
            db.add(budget)
            db.flush()
        db.add(BudgetItem(
            budget_id=budget.id,
            category=category,
            limit_amount=change.limit_amount,
            per_person=change.per_person,
            effective_on=change.effective_on,
            changed_by=current_user.id,
        ))
        db.commit()
    except Exception:
        db.rollback()
        raise
    # Return budget snapshot on that revision's effective date (including future dates).
    return _snapshot(group_id, period, change.effective_on, db, user_id=user_id)


@router.get("/budgets/me/{period}")
def get_personal_budget(
    period: str,
    as_of: date | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    first, last = bounds(period)
    day = as_of if as_of is not None else max(first, min(datetime.now(timezone.utc).date(), last))
    return _snapshot(None, period, day, db, user_id=current_user.id)


@router.put("/budgets/me/{period}/goals/{category}")
def set_personal_goal(
    period: str,
    category: str,
    change: GoalChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _set_goal(None, current_user.id, period, category, change, current_user, db)
