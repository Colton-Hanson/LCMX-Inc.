"""Pure administrative access policy; does not create a privileged endpoint.

An integrating route MUST authenticate using a distinct admin_users record and
admin-specific session, then persist denied-access audit rows server-side.
Do not reuse regular UserSession as proof of administrative privileges.
"""

from dataclasses import dataclass
from typing import Literal

GENERIC_LOGIN_ERROR = "Invalid email or password."

# Dashboard aggregate metrics only. Extend deliberately, never by wildcard.
ALLOWED_ADMIN_RESOURCES = frozenset({
    "dashboard_aggregate", "admin_list", "admin_grant", "admin_revoke",
})

# These categories of user-level data may never be accessed through admin APIs.
BLOCKED_USER_RESOURCES = frozenset({
    "user_profile", "user_email", "user_expenses", "user_receipts",
    "user_balances", "user_activity", "user_notifications", "user_sessions",
})


@dataclass(frozen=True)
class AccessDecision:
    allowed: bool
    reason: str
    audit_required: bool


def validate_admin_credentials(*, admin_exists: bool, password_matches: bool, active: bool) -> bool:
    """Return false for ANY failed credential or inactive-account condition.

    The adapter must look up admin_users and verify a password hash; even
    missing-account cases should use a dummy hash to limit timing differences.
    """
    return bool(admin_exists and password_matches and active)


def authorize_admin_action(
    *,
    admin_authenticated: bool,
    admin_active: bool,
    resource: str,
) -> AccessDecision:
    """Default deny; ALL denials require persistent audit logging.

    Audit persistence must occur even if the business operation rolls back.
    This returns policy only; it does not perform or claim to log anything.
    """
    if not admin_authenticated or not admin_active:
        return AccessDecision(False, "admin_auth_required", True)
    if resource in BLOCKED_USER_RESOURCES or resource.startswith("user_"):
        return AccessDecision(False, "user_data_forbidden", True)
    if resource not in ALLOWED_ADMIN_RESOURCES:
        return AccessDecision(False, "resource_not_allowed", True)
    return AccessDecision(True, "allowed", False)


def can_revoke_admin(*, target_admin_id: int, active_admin_ids: set[int]) -> bool:
    """Never revoke the last active admin; caller still enforces authorization."""
    return target_admin_id in active_admin_ids and len(active_admin_ids) > 1
