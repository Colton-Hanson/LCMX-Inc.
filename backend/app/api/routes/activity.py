"""Private activity history and in-app notifications."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.session import get_db
from models import Activity, Expense, ExpenseSplit, Group, Settlement, Split, User, UserGroup

router = APIRouter(tags=["Activity"])


@router.get("/activity")
def list_activity(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    accepted_groups = db.query(UserGroup.group_id).filter(
        UserGroup.user_id == current_user.id, UserGroup.invite_status == "accepted")
    split_ids = (
        db.query(ExpenseSplit.expense_id)
        .join(Split, Split.id == ExpenseSplit.split_id)
        .filter(Split.user_id == current_user.id)
    )
    expenses = (
        db.query(Expense, Group.name)
        .join(Group, Group.id == Expense.group_id)
        .filter(Expense.group_id.in_(accepted_groups),
                or_(Expense.paid_by == current_user.id, Expense.id.in_(split_ids)))
        .all()
    )
    settlements = (
        db.query(Settlement, Group.name)
        .join(Group, Group.id == Settlement.group_id)
        .filter(Settlement.group_id.in_(accepted_groups), or_(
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
    persisted = db.query(Activity).filter(Activity.owner_id == current_user.id).all()
    # Retain the old ledger-derived feed for expenses predating this migration.
    covered = {(_kind(row.event_type), row.resource_id) for row in persisted
               if row.event_type in ('expense_created', 'receipt_confirmed', 'settlement_recorded')}
    rows = [row for row in rows if (row['kind'], row['id']) not in covered]
    rows.extend(_serialize(row) for row in persisted)
    rows.sort(key=lambda row: (row["at"], row["kind"], row["id"]), reverse=True)
    return rows


def _kind(event_type):
    if event_type.startswith(('expense_', 'receipt_')):
        return 'expense'
    if event_type.startswith('settlement_'):
        return 'settlement'
    return 'membership'


def _serialize(row):
    return {'id': row.resource_id if row.resource_id is not None else row.id,
            'activity_id': row.id, 'kind': _kind(row.event_type), 'event_type': row.event_type,
            'group_id': row.group_id, 'group_name': row.group_name, 'actor_id': row.actor_id,
            'title': row.title, 'amount': str(row.amount) if row.amount is not None else None,
            'at': row.created_at.isoformat(), 'is_read': row.is_read,
            'is_notification': row.is_notification}


def _notifications(db, user_id):
    return db.query(Activity).filter(Activity.owner_id == user_id, Activity.is_notification.is_(True))


@router.get('/notifications')
def list_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = _notifications(db, current_user.id).order_by(Activity.created_at.desc(), Activity.id.desc()).all()
    return [{**_serialize(row), 'id': row.id, 'resource_id': row.resource_id} for row in rows]


@router.get('/notifications/unread-count')
def notification_count(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {'unread_count': _notifications(db, current_user.id).filter(Activity.is_read.is_(False)).count()}


@router.put('/notifications/read-all')
def read_all_notifications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    count = _notifications(db, current_user.id).filter(Activity.is_read.is_(False)).update(
        {Activity.is_read: True}, synchronize_session=False)
    db.commit()
    return {'marked_read': count}


@router.put('/notifications/{notification_id}/read')
def read_notification(notification_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = _notifications(db, current_user.id).filter(Activity.id == notification_id).one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail='Notification not found.')
    row.is_read = True
    db.commit()
    return {'id': notification_id, 'is_read': True}
