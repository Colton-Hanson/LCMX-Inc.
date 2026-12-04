"""
SQLAlchemy models — built directly from the ERD draft
(database_tables_expenses_app.txt).

FLAGGED GAPS (confirm with team before treating this as final):
  1. `items` table is referenced by item_splits and item_and_expense but
     was never defined in the draft. Added a minimal placeholder below —
     needs real columns (name? price? quantity?).
  2. `splits` / `expense_splits` have no amount/portion column, so there's
     currently no way to store how much each person owes.
  3. `balances` has no amount column, so it can track THAT two users have
     a balance but not WHAT it is.
"""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Text,
    ForeignKey,
    PrimaryKeyConstraint,
    UniqueConstraint,
    Numeric,
    DateTime,
    Boolean,
    CheckConstraint,
    Date,
    Index,
)

from sqlalchemy.dialects.postgresql import JSONB, TIMESTAMP
from sqlalchemy.orm import declarative_base, synonym

def utcnow():
    return datetime.now(timezone.utc)


Base = declarative_base()


# === Users and Groups ===

class User(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(
        DateTime(timezone=True),
        default=utcnow,
        nullable=False,
    )

    photo_url = Column(String(512), nullable=True)

    notify_group_invite = Column(
        Boolean,
        nullable=False,
        server_default="true",
    )
    notify_new_expense = Column(
        Boolean,
        nullable=False,
        server_default="true",
    )
    notify_settlement = Column(
        Boolean,
        nullable=False,
        server_default="true",
    )
    notify_removed_from_group = Column(
        Boolean,
        nullable=False,
        server_default="true",
    )

    email_verified = Column(
        Boolean,
        nullable=False,
        server_default="false",
    )
    pending_email = Column(String(255), nullable=True)

class Group(Base):
    __tablename__ = "groups"

    __table_args__ = (
        CheckConstraint(
            "group_type IN ('roommate', 'partner', 'family', 'outing')",
            name="ck_groups_group_type",
        ),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    group_type = Column(String(20), nullable=False)
    created_by = Column(BigInteger, ForeignKey("users.id"), nullable=False)

class UserGroup(Base):
    __tablename__ = "user_groups"

    user_id = Column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
    )

    group_id = Column(
        BigInteger,
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
    )

    is_admin = Column(Boolean, nullable=False, server_default="false")
    invite_status = Column(
        String(20),
        nullable=False,
        server_default="pending",
    )
    split_percentage = Column(Numeric(5, 2), nullable=True)

    __table_args__ = (
        PrimaryKeyConstraint("user_id", "group_id"),
        CheckConstraint(
            "invite_status IN ('pending', 'accepted', 'declined')",
            name="ck_user_groups_invite_status",
        ),
    )

# === Things associated with one group ===

class Event(Base):
    __tablename__ = "events"

    id = Column(BigInteger, primary_key=True, autoincrement=True)

    group_id = Column(
        BigInteger,
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
    )

    name = Column(String(100), nullable=False)
    # (retired) paid = Column(Boolean, server_default = 'false')
    # (retired) category = Column(String(20), nullable = True)

    # __table_args__ = (
    #     CheckConstraint(
    #         "category IN ('food', 'rent', 'entertainment', 'other')",
    #         name="ck_events_category",
    #     ),
    # )


class EventMember(Base):
    __tablename__ = "event_members"

    event_id = Column(
        BigInteger,
        ForeignKey("events.id", ondelete="CASCADE"),
        nullable=False,
    )

    user_id = Column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
    )

    __table_args__ = (
        PrimaryKeyConstraint("event_id", "user_id"),
    )

class ItemizedExpense(Base):
    """A receipt-derived expense made up of individual line items."""
    __tablename__ = "itemized_expenses"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    group_id = Column(BigInteger, ForeignKey("groups.id"), nullable=False)


class Expense(Base):
    """A manually-entered expense shared by group members."""
    __tablename__ = "expenses"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    group_id = Column(BigInteger, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    paid_by = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    created_by = Column(BigInteger, ForeignKey("users.id", name="fk_expenses_created_by"), nullable=True)
    paid = Column(Boolean, server_default="false", nullable=False)
    category = Column(String(30), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    event_id = Column(BigInteger, ForeignKey("events.id"), nullable=True)
    receipt_id = Column(BigInteger, ForeignKey("receipts.id"), nullable=True)
    due_date = Column(Date, nullable=True)
    repeats_monthly = Column(Boolean, nullable=False, server_default="false", default=False)
    next_due_date = Column(Date, nullable=True)
    recurrence_source_id = Column(BigInteger, ForeignKey("expenses.id", ondelete="SET NULL"), nullable=True)

    __table_args__ = (
        CheckConstraint("amount > 0", name="ck_expenses_amount_positive"),
        UniqueConstraint("recurrence_source_id", "due_date", name="uq_expense_recurrence_due"),
        Index("ix_expenses_next_due_date", "next_due_date"),
        CheckConstraint(
            "length(trim(category)) > 0 AND category <> 'overall'",
            name="ck_expenses_category",
        ),
    )

class Budget(Base):
    __tablename__ = "budgets"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    group_id = Column(BigInteger, ForeignKey("groups.id"), nullable=True)
    user_id = Column(BigInteger, ForeignKey("users.id", name="fk_budgets_user_id", ondelete="CASCADE"), nullable=True)
    period = Column(String(7), nullable=False)
    created_by = Column(BigInteger, ForeignKey("users.id", name="fk_budgets_created_by"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("group_id", "period", name="uq_budgets_group_period"),
        UniqueConstraint("user_id", "period", name="uq_budgets_user_period"),
        CheckConstraint("(group_id IS NULL) <> (user_id IS NULL)", name="ck_budgets_owner"),
        CheckConstraint("period ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'", name="ck_budgets_period"),
    )


class Settlement(Base):
    __tablename__ = "settlements"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    group_id = Column(BigInteger, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False)
    paid_by = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    recipient = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    amount = Column(Numeric(10,2), nullable=False)
    recorded_by = Column(BigInteger, ForeignKey("users.id"), nullable=True)
    settlement_time = Column(DateTime, nullable=False)


# === Items (NOT in original draft — inferred placeholder, see note above) ===

class Item(Base):
    __tablename__ = "items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=True)
    quantity = Column(BigInteger, nullable=False)
    unit_price = Column(Numeric(10,2), nullable=False)
    line_total = Column(Numeric(10,2), nullable=False)
    position = Column(BigInteger, nullable=False)

    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_items_quantity_positive"),
        CheckConstraint("unit_price >= 0", name="ck_items_unit_price_nonnegative"),
        CheckConstraint("line_total = quantity * unit_price", name="ck_items_line_total_accurate"),
        CheckConstraint("position >= 0", name="ck_items_position_nonnegative"),
    )


# === Splits ===

class Split(Base):
    __tablename__ = "splits"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    amount = Column(Numeric(10, 2), nullable=True)


class ExpenseSplit(Base):
    __tablename__ = "expense_splits"

    expense_id = Column(BigInteger, ForeignKey("expenses.id"), nullable=False)
    split_id = Column(BigInteger, ForeignKey("splits.id"), nullable=False)

    __table_args__ = (PrimaryKeyConstraint("expense_id", "split_id"),)


class ItemAssignment(Base):
    __tablename__ = "item_assignments"

    id = Column(BigInteger, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    receipt_item_id = Column(BigInteger, ForeignKey("items.id", ondelete="CASCADE"), nullable=False)
    share = Column(Numeric(10,2), nullable=False)

    __table_args__ = (
        PrimaryKeyConstraint("id", "user_id", "receipt_item_id"),
        UniqueConstraint("receipt_item_id", "user_id", name="uq_item_assignments_item_user"),
        CheckConstraint("share > 0"),
    )


# class EventSplit(Base):
#     __tablename__ = "event_splits"

#     event_id = Column(BigInteger, ForeignKey("events.id"), nullable=False)
#     split_id = Column(BigInteger, ForeignKey("splits.id"), nullable=False)

#     __table_args__ = (PrimaryKeyConstraint("event_id", "split_id"),)


# === Objects w/ multiple parts ===

class ItemAndExpense(Base):
    """Join table: which items belong to which itemized expense."""
    __tablename__ = "item_and_expense"

    item_id = Column(BigInteger, ForeignKey("items.id"), nullable=False)
    itemized_expense_id = Column(
        BigInteger, ForeignKey("itemized_expenses.id"), nullable=False
    )

    __table_args__ = (
        PrimaryKeyConstraint("item_id", "itemized_expense_id"),
    )


class BudgetItem(Base):
    """Append-only budget goal revisions, taking effect on a given calendar day."""
    __tablename__ = "budget_items"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    budget_id = Column(BigInteger, ForeignKey("budgets.id"), nullable=False)
    category = Column(String(30), nullable=False)
    per_person = Column(Boolean, nullable=False, server_default="false", default=False)
    limit_amount = Column(Numeric(10, 2), nullable=False)
    effective_on = Column(Date, nullable=False)
    changed_by = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    __table_args__ = (
        UniqueConstraint("budget_id", "category", "effective_on", name="uq_budget_item_effective"),
        CheckConstraint("length(trim(category)) > 0", name="ck_budget_item_category"),
        CheckConstraint("limit_amount > 0", name="ck_budget_item_positive"),
        Index("ix_budget_item_lookup", "budget_id", "category", "effective_on"),
    )


class Balance(Base):
    __tablename__ = "balances"

    group_id = Column(
        BigInteger,
        ForeignKey("groups.id", ondelete="CASCADE"),
        nullable=False,
    )
    user_1_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    user_2_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    indebted_party = Column(BigInteger, ForeignKey("users.id"), nullable=True)
    debt = Column(Numeric(10, 2), nullable=False, default=0)

    __table_args__ = (
        PrimaryKeyConstraint("group_id", "user_1_id", "user_2_id"),
        CheckConstraint(
            "indebted_party IS NULL OR indebted_party IN (user_1_id, user_2_id)",
            name="ck_balances_indebted_party",
        ),
        CheckConstraint("debt >= 0", name="ck_balances_debt_nonneg"),
        CheckConstraint("user_1_id < user_2_id", name="ck_balances_user_order"),
        CheckConstraint(
            "(debt = 0 AND indebted_party IS NULL) OR "
            "(debt > 0 AND indebted_party IS NOT NULL)",
            name="ck_balances_debt_direction",
        ),
    )

class UserSession(Base):
    __tablename__ = "sessions"

    id = Column(
        BigInteger,
        primary_key=True,
        autoincrement=True,
    )

    user_id = Column(
        BigInteger,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    token_hash = Column(
        String(255),
        nullable=False,
        unique=True,
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        default=utcnow,
        nullable=False,
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False,
    )

    revoked = Column(
        Boolean,
        nullable=False,
        server_default="false",
    )


# === Audit Log ===

class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    table_name = Column(Text, nullable=False)
    record_id = Column(BigInteger, nullable=False)
    action = Column(Text, nullable=False)
    old_data = Column(JSONB, nullable=True)
    new_data = Column(JSONB, nullable=True)
    changed_by = Column(BigInteger, ForeignKey("users.id"), nullable=True)
    changed_at = Column(TIMESTAMP(timezone=True), default=datetime.utcnow, nullable=False)



# === Receipts ===
class Receipt(Base):
    __tablename__ = "receipts"
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    group_id = Column(BigInteger, ForeignKey("groups.id"), nullable=False)
    uploader = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    expense_id = Column(BigInteger, ForeignKey("expenses.id"), nullable=True)
    file_path = Column(String(1024), nullable=True)
    file_type = Column(String(16), nullable=False)
    size = Column(BigInteger, nullable=False)
    status = Column(String(255), nullable=False)
    store = Column(String(255), nullable=True)
    store_location = Column(String(255), nullable=True)
    receipt_date = Column(Date, nullable=True)
    subtotal = Column(Numeric(10, 2), nullable=True)
    tax = Column(Numeric(10, 2), nullable=True)
    tip = Column(Numeric(10, 2), nullable=True)
    fees = Column(Numeric(10, 2), nullable=True)
    discounts = Column(Numeric(10, 2), nullable=True)
    discount = synonym("discounts")  # Existing backend/API spelling.
    total = Column(Numeric(10, 2), nullable=True)

    __table_args__ = (
    CheckConstraint(
        "file_type IN ('jpg', 'png', 'jpeg', 'pdf', 'png', 'img', 'heic')",
        name="ck_receipts_file_type",
    ),
    CheckConstraint(
        "status IN ('uploaded', 'reading', 'read', 'failed', 'abandoned', 'confirmed')",
        name="ck_receipts_status",
    ),
        Index("idx_confirmed_created_at", "status", "receipt_date"),
    )

class Receipt_Item(Base):
    __tablename__ = "receipt_items"
    receipt_id = Column(BigInteger, ForeignKey("receipts.id"), nullable=False)
    item_id = Column(BigInteger, ForeignKey("items.id"), nullable=False)

    __table_args__ = (
        PrimaryKeyConstraint("receipt_id", "item_id"),
    )


# === Admin stuff
class Admin_Users(Base): # Note: never store user data that violater was attempting to see. Only store the path.
    __tablename__ = "admin_users"
    id = Column(BigInteger, primary_key =True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False) # stored lowercase
    password_hash = Column(String(255), nullable=False) # made with same hash function as normal users
    name = Column(String(255), nullable=True)
    is_active = Column(Boolean, server_default="true")
    created_by = Column(BigInteger, ForeignKey("admin_users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

class Admin_Access_Log(Base):
    __tablename__ = "admin_access_logs"
    id = Column(BigInteger, primary_key =True, autoincrement=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
    admin_id = Column(BigInteger, ForeignKey("admin_users.id"), nullable=True)
    user_id = Column(BigInteger, ForeignKey("users.id"), nullable=True)
    path = Column(String(1024), nullable=True)
    method = Column(String(32), nullable=True) # GET, POST, etc.
    reason = Column(String(1024), nullable=True) # Reason attempt was blocked


class SiteAdmin(Base):
    """Legacy admin role table retained for migration compatibility."""

    __tablename__ = "site_admins"

    user_id = Column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)


class AdminAccessLog(Base):
    """A refused crossing of the admin boundary. ponytail: no retention job until this table is large."""

    __tablename__ = "admin_access_log"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    actor_id = Column(BigInteger, ForeignKey("users.id"), nullable=False)
    path = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class Activity(Base):
    """Private event history and optional in-app notification per recipient."""
    __tablename__ = 'activity'
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    owner_id = Column(BigInteger, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    actor_id = Column(BigInteger, ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    group_id = Column(BigInteger, ForeignKey('groups.id', ondelete='CASCADE'), nullable=False)
    group_name = Column(String(100), nullable=False)
    event_type = Column(String(40), nullable=False)
    resource_id = Column(BigInteger, nullable=True)
    title = Column(String(255), nullable=False)
    amount = Column(Numeric(10, 2), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    is_notification = Column(Boolean, nullable=False, server_default='false')
    is_read = Column(Boolean, nullable=False, server_default='false')
    __table_args__ = (Index('ix_activity_owner_time', 'owner_id', 'created_at'),)


class AdminSession(Base):
    """Separate opaque sessions; never accepted by customer authentication."""
    __tablename__ = 'admin_sessions'
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    admin_id = Column(BigInteger, ForeignKey('admin_users.id', ondelete='CASCADE'), nullable=False, index=True)
    token_hash = Column(String(255), nullable=False, unique=True)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked = Column(Boolean, nullable=False, server_default='false')
