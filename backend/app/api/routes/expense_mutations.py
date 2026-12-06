from app.services.activity_persistence import expense_people, record_activity
"""It7-12: edit/delete a manual expense and its financial effects together.

The edit-rights requirement and event_id migration are not finalized yet. Until
then, restrict mutations to group admins and refuse changing the expense group.
"""

from collections import defaultdict
from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.memberships import require_group_membership
from app.db.session import get_db
from app.schemas.expenses import ExpenseCreate
from app.services.expense_persistence import update_balances
from app.services.expense_validation import validate_expense
from app.services.recurrence_rules import next_monthly_occurrence
from models import Expense, ExpenseSplit, Group, Receipt, Receipt_Item, ItemAssignment, Split, User


router = APIRouter(tags=["Expense Mutations"])


class ExpenseUpdate(ExpenseCreate):
    """PUT replaces a manual expense's editable fields and participant shares."""


class ExpenseUpdateResult(BaseModel):
    id: int
    group_id: int
    description: str
    amount: Decimal
    paid_by: int
    created_by: int | None = None
    receipt_id: int | None = None
    event_id: int | None
    category: str | None
    due_date: date | None = None
    repeats_monthly: bool = False
    next_due_date: date | None = None
    shares: dict[int, Decimal]
    rounding_adjusted_member_ids: list[int]


def _expense_and_permission(expense_id: int, user: User, db: Session, allow_creator: bool = False) -> Expense:
    expense = db.get(Expense, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found.")
    membership = require_group_membership(expense.group_id, user, db)
    # Edit: the person who added it or a group admin. Delete: group admin only.
    if not membership.is_admin and not (allow_creator and expense.created_by == user.id):
        raise HTTPException(
            status_code=403,
            detail="Only the person who added this expense or a group administrator may edit it."
            if allow_creator else "Only group administrators may delete expenses for now.",
        )
    return expense


def _load_splits(expense_id: int, db: Session):
    return (
        db.query(ExpenseSplit, Split)
        .join(Split, Split.id == ExpenseSplit.split_id)
        .filter(ExpenseSplit.expense_id == expense_id)
        .all()
    )


def _remove_splits_and_reverse(expense: Expense, db: Session) -> None:
    """Subtract only this expense's contributions from the existing net balances.

    This preserves other expenses' effects, and will also preserve recorded
    settlements once those are introduced in It7-13.
    """
    old_shares = defaultdict(lambda: Decimal("0.00"))
    old_rows = _load_splits(expense.id, db)
    for _, split in old_rows:
        old_shares[split.user_id] += Decimal(split.amount)

    update_balances(
        expense.group_id,
        expense.paid_by,
        {user_id: -amount for user_id, amount in old_shares.items()},
        db,
    )
    # Delete join rows first to avoid FK violations. Split rows are not reused.
    for link, split in old_rows:
        db.delete(link)
    db.flush()
    for _, split in old_rows:
        db.delete(split)


def _save_new_splits(expense: Expense, shares: dict[int, Decimal], db: Session):
    for user_id, amount in shares.items():
        split = Split(user_id=user_id, amount=amount)
        db.add(split)
        db.flush()
        db.add(ExpenseSplit(expense_id=expense.id, split_id=split.id))
    update_balances(expense.group_id, expense.paid_by, shares, db)


def _lock_group_and_expense(expense: Expense, db: Session) -> Expense:
    # Same group lock used by expense creation: serialize balance mutations.
    db.query(Group).filter(Group.id == expense.group_id).with_for_update().one()
    locked = (
        db.query(Expense)
        .filter(Expense.id == expense.id, Expense.group_id == expense.group_id)
        .with_for_update()
        .one_or_none()
    )
    if locked is None:
        raise HTTPException(status_code=404, detail="Expense not found.")
    return locked


@router.put("/expenses/{expense_id}", response_model=ExpenseUpdateResult)
def update_expense(
    expense_id: int,
    payload: ExpenseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Replace an expense's data, splits, and net balance contributions atomically."""
    try:
        expense = _expense_and_permission(expense_id, current_user, db, allow_creator=True)
        if payload.group_id != expense.group_id:
            raise HTTPException(status_code=422, detail="An expense cannot change groups.")
        validated = validate_expense(payload, current_user, db, expense.created_by)
        expense = _lock_group_and_expense(expense, db)

        # A receipt-confirmation workflow will own edits to receipt-derived
        # expenses in a later iteration. Do not silently desynchronize items.
        if db.query(Receipt.id).filter(Receipt.expense_id == expense.id).first():
            raise HTTPException(
                status_code=409,
                detail="This expense has a linked receipt; use PUT /receipts/{receipt_id}/confirmed to edit its items and shares.",
            )

        # Existing clients omit recurrence fields: preserve the stored schedule.
        if "repeats_monthly" in payload.model_fields_set or "due_date" in payload.model_fields_set:
            repeats = payload.repeats_monthly if "repeats_monthly" in payload.model_fields_set else expense.repeats_monthly
            due = payload.due_date if "due_date" in payload.model_fields_set else expense.due_date
            if repeats and due is None:
                raise HTTPException(status_code=422, detail="Recurring expenses require a due date.")
            if expense.recurrence_source_id is not None and (repeats or due != expense.due_date):
                raise HTTPException(status_code=422, detail="Cannot reschedule a generated occurrence.")
            if expense.repeats_monthly and repeats and due != expense.due_date:
                raise HTTPException(status_code=422, detail="Stop this recurrence before changing its schedule.")
            if repeats and not expense.repeats_monthly:
                expense.next_due_date = next_monthly_occurrence(due, due_day=due.day)
            elif not repeats:
                expense.next_due_date = None
            expense.repeats_monthly = repeats
            expense.due_date = due

        old_people = expense_people(db, expense)
        _remove_splits_and_reverse(expense, db)
        expense.name = payload.description
        expense.amount = payload.amount
        expense.paid_by = payload.paid_by
        expense.event_id = payload.event_id
        expense.category = payload.category
        _save_new_splits(expense, validated["shares"], db)
        record_activity(db, event_type="expense_updated", actor_id=current_user.id, group_id=expense.group_id,
                        involved_ids=old_people | set(validated["shares"]) | {expense.paid_by},
                        resource_id=expense.id, title=expense.name, amount=expense.amount)
        db.commit()
        db.refresh(expense)
        return ExpenseUpdateResult(
            id=expense.id,
            group_id=expense.group_id,
            description=expense.name,
            amount=expense.amount,
            paid_by=expense.paid_by,
            created_by=expense.created_by,
            event_id=expense.event_id,
            category=expense.category,
            due_date=expense.due_date,
            repeats_monthly=expense.repeats_monthly,
            next_due_date=expense.next_due_date,
            shares=validated["shares"],
            rounding_adjusted_member_ids=validated["rounding_adjusted_member_ids"],
        )
    except Exception:
        db.rollback()
        raise


@router.delete("/expenses/{expense_id}", status_code=status.HTTP_200_OK)
def delete_expense(
    expense_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Remove a manual expense and reverse its contributions in one transaction."""
    try:
        expense = _expense_and_permission(expense_id, current_user, db)
        expense = _lock_group_and_expense(expense, db)
        if db.query(Receipt.id).filter(Receipt.expense_id == expense.id).first():
            # Preserve extracted data for history, but remove its financial assignments.
            linked = db.query(Receipt).filter(Receipt.expense_id == expense.id).with_for_update().all()
            for receipt in linked:
                item_ids = db.query(Receipt_Item.item_id).filter(Receipt_Item.receipt_id == receipt.id)
                db.query(ItemAssignment).filter(ItemAssignment.receipt_item_id.in_(item_ids.statement)).delete(synchronize_session=False)
                receipt.expense_id = None
                receipt.status = "abandoned"
            db.flush()
        record_activity(db, event_type="expense_deleted", actor_id=current_user.id, group_id=expense.group_id,
                        involved_ids=expense_people(db, expense), resource_id=expense.id,
                        title=expense.name, amount=expense.amount)
        _remove_splits_and_reverse(expense, db)
        db.delete(expense)
        db.commit()
        return {"message": "Expense deleted.", "expense_id": expense_id}
    except Exception:
        db.rollback()
        raise
