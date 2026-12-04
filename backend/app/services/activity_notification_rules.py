"""Pure Sprint 8 activity/notification policy; no database dependencies.

Callers must persist an activity record in the SAME transaction as the change.
Only deliver a notification to a user selected by recipients_for_event().
Database queries for activity/notifications must additionally filter owner_id.
"""

from dataclasses import dataclass
from typing import Mapping

# The names match the existing ProfileResponse notification settings.
NOTIFICATION_SETTING = {
    "group_invited": "notify_group_invite",
    "expense_created": "notify_new_expense",
    "expense_updated": "notify_new_expense",
    "expense_deleted": "notify_new_expense",
    "receipt_confirmed": "notify_new_expense",
    "settlement_recorded": "notify_settlement",
    "member_removed": "notify_removed_from_group",
}

ACTIVITY_ONLY = frozenset({"member_joined", "member_left", "receipt_picture_deleted", "member_declined"})
KNOWN_EVENTS = frozenset(NOTIFICATION_SETTING) | ACTIVITY_ONLY


@dataclass(frozen=True)
class ActivityPlan:
    event_type: str
    actor_id: int
    group_id: int
    recipient_ids: tuple[int, ...]
    notification_ids: tuple[int, ...]


def recipients_for_event(
    *,
    event_type: str,
    actor_id: int,
    group_id: int,
    involved_ids: set[int],
    eligible_ids: set[int],
    preferences_by_user: Mapping[int, Mapping[str, bool]],
    exclude_actor_from_notifications: bool = True,
) -> ActivityPlan:
    """Plan private per-user activity rows and optional notifications.

    involved_ids is the set affected by the event (NOT every user in the app).
    eligible_ids is caller-authorized visibility (typically accepted group members,
    or the just-removed member for removal notifications). Never infer eligibility
    from the activity payload; the caller must check it against persistence.

    Missing notification settings fail closed. Events without a configured
    notification setting still produce activity rows.
    """
    if event_type not in KNOWN_EVENTS:
        raise ValueError("Unknown activity event type.")
    if actor_id <= 0 or group_id <= 0:
        raise ValueError("Actor and group must have positive IDs.")
    if any(not isinstance(uid, int) or isinstance(uid, bool) or uid <= 0
           for uid in involved_ids | eligible_ids):
        raise ValueError("Recipient IDs must be positive integers.")

    recipients = tuple(sorted(involved_ids & eligible_ids))
    setting = NOTIFICATION_SETTING.get(event_type)
    if setting is None:
        notifications = ()
    else:
        notifications = tuple(uid for uid in recipients
                              if (not exclude_actor_from_notifications or uid != actor_id)
                              and preferences_by_user.get(uid, {}).get(setting) is True)
    return ActivityPlan(event_type, actor_id, group_id, recipients, notifications)


def private_rows(rows, *, current_user_id: int):
    """Defensive post-query owner check. Caller MUST also filter at SQL level."""
    if not isinstance(current_user_id, int) or isinstance(current_user_id, bool) or current_user_id <= 0:
        raise ValueError("A valid authenticated user ID is required.")
    return [row for row in rows if row["owner_id"] == current_user_id]


def unread_count(rows, *, current_user_id: int) -> int:
    return sum(not row["is_read"] for row in private_rows(rows, current_user_id=current_user_id))


def can_mark_read(*, current_user_id: int, owner_id: int) -> bool:
    return current_user_id > 0 and current_user_id == owner_id
