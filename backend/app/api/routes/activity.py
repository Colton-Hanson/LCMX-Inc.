"""Activity is a read of rows that already exist. Membership changes are not stored, so they cannot be listed."""

from fastapi import APIRouter, Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from models import Expense, ExpenseSplit, Group, Settlement, Split, User

router = APIRouter(tags=["Activity"])


@router.get("/activity")
def list_activity(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    split_ids = (
        db.query(ExpenseSplit.expense_id)
        .join(Split, Split.id == ExpenseSplit.split_id)
        .filter(Split.user_id == current_user.id)
    )
    expenses = (
        db.query(Expense, Group.name)
        .join(Group, Group.id == Expense.group_id)
        .filter(or_(Expense.paid_by == current_user.id, Expense.id.in_(split_ids)))
        .all()
    )
    settlements = (
        db.query(Settlement, Group.name)
        .join(Group, Group.id == Settlement.group_id)
        .filter(or_(
            Settlement.paid_by == current_user.id,
            Settlement.recipient == current_user.id,
        ))
        .all()
    )

    rows = [
        {
            "kind": "expense",
            "id": expense.id,
            "group_name": group_name,
            "title": expense.name,
            "amount": str(expense.amount),
            "at": expense.created_at.isoformat(),
        }
        for expense, group_name in expenses
    ]
    rows.extend(
        {
            "kind": "settlement",
            "id": settlement.id,
            "group_name": group_name,
            "title": "Payment",
            "amount": str(settlement.amount),
            "at": settlement.settlement_time.isoformat(),
        }
        for settlement, group_name in settlements
    )
    rows.sort(key=lambda row: (row["at"], row["kind"], row["id"]), reverse=True)
    return rows
