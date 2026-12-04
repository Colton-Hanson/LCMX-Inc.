"""Persist private per-user events in the caller's transaction."""
from sqlalchemy import insert, select
from models import Activity, ExpenseSplit, Group, Split, User, UserGroup
from app.services.activity_notification_rules import NOTIFICATION_SETTING, recipients_for_event


def expense_people(db, expense):
    return {expense.paid_by} | {row[0] for row in db.execute(
        select(Split.user_id).join(ExpenseSplit, ExpenseSplit.split_id == Split.id)
        .where(ExpenseSplit.expense_id == expense.id)).all()}


def record_activity(db, *, event_type, actor_id, group_id, involved_ids=None,
                    resource_id=None, title, amount=None, extra_eligible=()):
    """Only accepted, involved users (or explicitly authorized invite/removal targets)."""
    accepted = {row[0] for row in db.execute(select(UserGroup.user_id).where(
        UserGroup.group_id == group_id, UserGroup.invite_status == 'accepted')).all()}
    eligible = accepted | set(extra_eligible)
    involved = eligible if involved_ids is None else set(involved_ids) | {actor_id}
    recipients = eligible & involved
    if not recipients:
        return
    setting = NOTIFICATION_SETTING.get(event_type)
    preferences = {}
    if setting:
        preferences = {uid: {setting: value} for uid, value in db.execute(
            select(User.id, getattr(User, setting)).where(User.id.in_(recipients))).all()}
    plan = recipients_for_event(event_type=event_type, actor_id=actor_id, group_id=group_id,
                                involved_ids=involved, eligible_ids=eligible, preferences_by_user=preferences)
    group_name = db.execute(select(Group.name).where(Group.id == group_id)).scalar_one()
    rows = [dict(owner_id=uid, actor_id=actor_id, group_id=group_id, group_name=group_name,
                 event_type=event_type, resource_id=resource_id, title=title, amount=amount,
                 is_notification=uid in plan.notification_ids, is_read=False)
            for uid in plan.recipient_ids]
    if rows:
        db.execute(insert(Activity), rows)
