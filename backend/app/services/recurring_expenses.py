from app.services.activity_persistence import record_activity
"""Generate due monthly copies using the existing expense and balance services."""
from datetime import date, datetime, time, timezone
from types import SimpleNamespace

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas.expenses import ExpenseCreate
from app.services.expense_persistence import save_expense, update_balances
from app.services.expense_validation import validate_expense
from app.services.recurrence_rules import next_monthly_occurrence
from models import Expense, ExpenseSplit, Group, Split


def process_due_expenses(db: Session, *, through: date | None = None, group_id: int | None = None):
    """Run once per day; safely catch up missed months. Returns created and skipped counts."""
    through = through or datetime.now(timezone.utc).date()
    query = db.query(Expense.id, Expense.group_id).filter(
        Expense.repeats_monthly.is_(True), Expense.next_due_date <= through)
    if group_id is not None:
        query = query.filter(Expense.group_id == group_id)
    candidates = query.order_by(Expense.group_id, Expense.id).all()
    db.commit()  # Release initial read transaction before obtaining group locks.
    created, skipped = 0, []
    for source_id, gid in candidates:
        try:
            group = db.query(Group).filter(Group.id == gid).with_for_update().one_or_none()
            source = db.query(Expense).filter(Expense.id == source_id).with_for_update().populate_existing().one_or_none()
            if group is None or source is None or not source.repeats_monthly or source.next_due_date is None:
                db.rollback()
                continue
            if source.next_due_date > through:
                db.rollback()
                continue
            shares = dict(db.query(Split.user_id, Split.amount).join(
                ExpenseSplit, ExpenseSplit.split_id == Split.id).filter(ExpenseSplit.expense_id == source.id).all())
            payload = ExpenseCreate(group_id=gid, description=source.name, amount=source.amount,
                                    paid_by=source.paid_by, event_id=source.event_id, category=source.category,
                                    participant_ids=list(shares), split_method="custom", split_values=shares)
            # Recheck current membership; never create debt for removed members.
            validated = validate_expense(payload, SimpleNamespace(id=source.paid_by), db)
            count = 0
            while source.next_due_date <= through:
                due = source.next_due_date
                if not db.query(Expense.id).filter(Expense.recurrence_source_id == source.id, Expense.due_date == due).first():
                    copy = save_expense(payload, validated["shares"], db, created_by=source.created_by)
                    copy.due_date = due
                    copy.recurrence_source_id = source.id
                    copy.created_at = datetime.combine(due, time.min, tzinfo=timezone.utc)
                    update_balances(gid, source.paid_by, validated["shares"], db)
                    record_activity(db, event_type="expense_created", actor_id=source.paid_by, group_id=gid,
                                    involved_ids=set(shares) | {source.paid_by}, resource_id=copy.id,
                                    title=copy.name, amount=copy.amount)
                    db.flush()
                    count += 1
                source.next_due_date = next_monthly_occurrence(due, due_day=source.due_date.day)
            db.commit()
            created += count
        except HTTPException as exc:
            db.rollback()
            skipped.append({"expense_id": source_id, "reason": str(exc.detail)})
        except Exception:
            db.rollback()
            raise
    return {"created": created, "skipped": skipped}
