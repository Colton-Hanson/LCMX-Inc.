"""Unit tests requiring no SQLAlchemy models or PostgreSQL."""

import pytest

from app.services.activity_notification_rules import (
    recipients_for_event, private_rows, unread_count, can_mark_read,
)
from app.services.admin_access_rules import (
    GENERIC_LOGIN_ERROR, authorize_admin_action, can_revoke_admin,
    validate_admin_credentials,
)


def plan(event="expense_created", prefs=None, involved=None, eligible=None):
    return recipients_for_event(
        event_type=event, actor_id=1, group_id=5,
        involved_ids=involved if involved is not None else {1, 2, 3},
        eligible_ids=eligible if eligible is not None else {1, 2},
        preferences_by_user=prefs if prefs is not None else {
            2: {"notify_new_expense": True, "notify_settlement": True},
        },
    )


def test_activity_only_visible_to_eligible_involved_members():
    p = plan()
    assert p.recipient_ids == (1, 2)
    assert p.notification_ids == (2,)


def test_disabled_or_missing_preferences_suppress_notifications_not_activity():
    p = plan(prefs={2: {"notify_new_expense": False}})
    assert p.recipient_ids == (1, 2)
    assert p.notification_ids == ()


def test_actor_not_notified_by_default():
    p = plan(prefs={1: {"notify_new_expense": True}, 2: {"notify_new_expense": True}})
    assert p.notification_ids == (2,)


def test_settlement_uses_correct_existing_setting():
    p = plan(event="settlement_recorded")
    assert p.notification_ids == (2,)


def test_removed_member_can_receive_activity_by_explicit_eligibility():
    p = plan(event="member_removed", involved={2}, eligible={2},
             prefs={2: {"notify_removed_from_group": True}})
    assert p.recipient_ids == (2,)
    assert p.notification_ids == (2,)


def test_activity_only_event_has_no_notification():
    p = plan(event="member_joined")
    assert p.recipient_ids == (1, 2)
    assert p.notification_ids == ()


def test_invalid_event_and_ids_rejected():
    with pytest.raises(ValueError):
        plan(event="wildcard")
    with pytest.raises(ValueError):
        plan(involved={-1})


def test_feed_and_unread_are_private():
    rows = [
        {"owner_id": 1, "is_read": False},
        {"owner_id": 1, "is_read": True},
        {"owner_id": 2, "is_read": False},
    ]
    assert private_rows(rows, current_user_id=1) == rows[:2]
    assert unread_count(rows, current_user_id=1) == 1
    assert can_mark_read(current_user_id=1, owner_id=2) is False
    assert can_mark_read(current_user_id=1, owner_id=1) is True


@pytest.mark.parametrize("exists,matches,active", [
    (False, True, True), (True, False, True), (True, True, False),
])
def test_admin_login_conditions_are_generic(exists, matches, active):
    assert not validate_admin_credentials(admin_exists=exists, password_matches=matches, active=active)
    assert GENERIC_LOGIN_ERROR == "Invalid email or password."


def test_valid_admin_credentials():
    assert validate_admin_credentials(admin_exists=True, password_matches=True, active=True)


@pytest.mark.parametrize("resource", ["user_profile", "user_receipts", "user_anything_else"])
def test_admin_cannot_read_private_user_data(resource):
    decision = authorize_admin_action(admin_authenticated=True, admin_active=True, resource=resource)
    assert decision.allowed is False
    assert decision.audit_required is True


def test_non_admin_denied_and_audited():
    d = authorize_admin_action(admin_authenticated=False, admin_active=True, resource="dashboard_aggregate")
    assert (d.allowed, d.audit_required) == (False, True)


def test_known_aggregate_authorized_and_unknown_denied():
    allowed = authorize_admin_action(admin_authenticated=True, admin_active=True, resource="dashboard_aggregate")
    unknown = authorize_admin_action(admin_authenticated=True, admin_active=True, resource="all_database_rows")
    assert allowed.allowed is True
    assert unknown.allowed is False and unknown.audit_required


def test_last_admin_not_revocable():
    assert not can_revoke_admin(target_admin_id=3, active_admin_ids={3})
    assert can_revoke_admin(target_admin_id=3, active_admin_ids={3, 4})
