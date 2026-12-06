from app.services.activity_persistence import expense_people, record_activity
"""Confirm reviewed receipt items into an expense and persist item shares."""

from collections import defaultdict
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator, model_validator
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.api.routes.memberships import require_group_membership
from app.api.routes.expense_mutations import _remove_splits_and_reverse, _save_new_splits
from app.api.routes.receipt_items import CorrectedItem, save_corrected_items
from app.api.routes.receipt_management import purge_confirmed_picture
from app.db.session import get_db
from app.schemas.expenses import normalize_category
from app.services.expense_persistence import save_expense, update_balances
from app.services.split_calculator import SplitCalculationError, calculate_splits
from app.services.receipt_amounts import ReceiptAmounts, update_amounts, allocate_receipt_amount
from models import Event, Expense, Group, Item, ItemAssignment, Receipt, Receipt_Item, User, UserGroup

router = APIRouter(prefix="/receipts", tags=["Receipts"])
MAX_MONEY = Decimal("99999999.99")


class ItemShare(BaseModel):
    user_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)

    @field_validator("amount", mode="before")
    @classmethod
    def no_floats(cls, value):
        if isinstance(value, (bool, float)):
            raise ValueError("Use decimal strings for amounts, e.g. '3.50'.")
        return value


class AssignedReceiptItem(BaseModel):
    item_id: int = Field(gt=0)
    shares: list[ItemShare] | None = Field(default=None, min_length=1, max_length=100)
    member_ids: list[int] | None = Field(default=None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def one_split_method(self):
        if (self.shares is None) == (self.member_ids is None):
            raise ValueError("Provide either explicit shares or member_ids for an even split.")
        if self.member_ids is not None and (any(i <= 0 for i in self.member_ids) or len(set(self.member_ids)) != len(self.member_ids)):
            raise ValueError("Provide unique positive member IDs.")
        return self


class ReceiptConfirmationRequest(ReceiptAmounts):
    paid_by: int = Field(gt=0)
    description: str = Field(min_length=1, max_length=100)
    assignments: list[AssignedReceiptItem] = Field(min_length=1, max_length=200)
    event_id: int | None = Field(default=None, gt=0)
    category: str | None = None

    @field_validator("category")
    @classmethod
    def validate_category(cls, value):
        return normalize_category(value)

    @field_validator("description")
    @classmethod
    def nonempty_description(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Description cannot be blank.")
        return value


class ConfirmationResponse(BaseModel):
    receipt_id: int
    expense_id: int
    status: str
    amount: Decimal
    shares: dict[int, Decimal]
    excluded_item_ids: list[int]


class ConfirmedItem(CorrectedItem):
    shares: list[ItemShare] | None = Field(default=None, min_length=1, max_length=100)
    member_ids: list[int] | None = Field(default=None, min_length=1, max_length=100)

    @model_validator(mode="after")
    def check_assignment(self):
        if self.shares is not None or self.member_ids is not None:
            AssignedReceiptItem(item_id=self.id or 1, shares=self.shares, member_ids=self.member_ids)
        return self


class ConfirmedReceiptEdit(ReceiptConfirmationRequest):
    assignments: list[AssignedReceiptItem] = Field(default_factory=list, max_length=0)
    items: list[ConfirmedItem] = Field(min_length=1, max_length=200)
    store: str | None = Field(default=None, max_length=255)
    store_location: str | None = Field(default=None, max_length=255)


EDIT_CONFIRMED_DENIED = "Only the person who added this expense or a group administrator can edit confirmed receipts."


def _may_edit_confirmed(membership, expense, user):
    """A group admin, or the person who created the linked expense (the Dec 6 edit rule)."""
    return bool(membership.is_admin or (expense is not None and expense.created_by == user.id))


@router.put("/{receipt_id}/confirmed", response_model=ConfirmationResponse)
def edit_confirmed_receipt(
    receipt_id: int,
    payload: ConfirmedReceiptEdit,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _confirm(receipt_id, payload, current_user, db, editing=True)


@router.post("/{receipt_id}/confirm", response_model=ConfirmationResponse, status_code=201)
def confirm_receipt(
    receipt_id: int,
    payload: ReceiptConfirmationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _confirm(receipt_id, payload, current_user, db)


def _confirm(receipt_id, payload, current_user, db, *, editing=False):
    """Create expense, splits, item assignments, balances, receipt link atomically.

    Items not present in `assignments` are excluded from the expense. An
    included item's positive shares must sum exactly to its stored line total.
    The original picture is removed after the financial transaction commits.
    """
    try:
        # Lock group first (same order as ordinary expense creation) to avoid
        # concurrent balance updates and to serialize receipt confirmations.
        receipt_group_id = db.query(Receipt.group_id).filter(Receipt.id == receipt_id).scalar()
        if receipt_group_id is None:
            raise HTTPException(status_code=404, detail="Receipt not found.")

        db.query(Group).filter(Group.id == receipt_group_id).with_for_update().one()
        receipt = db.get(Receipt, receipt_id, with_for_update=True)
        membership = require_group_membership(receipt.group_id, current_user, db)
        expense = None
        if editing:
            # Dec 6 rule: the person who made the expense or a group admin may edit it (see frontend/CHANGES_DEC6.md).
            expense = db.get(Expense, receipt.expense_id, with_for_update=True) if receipt.expense_id is not None else None
            if not _may_edit_confirmed(membership, expense, current_user):
                raise HTTPException(status_code=403, detail=EDIT_CONFIRMED_DENIED)
            if receipt.status != "confirmed" or receipt.expense_id is None:
                raise HTTPException(status_code=409, detail="Receipt is not linked to a confirmed expense.")
            if expense is None or expense.group_id != receipt.group_id:
                raise HTTPException(status_code=409, detail="Receipt expense is unavailable.")
            old_ids = db.query(Receipt_Item.item_id).filter(Receipt_Item.receipt_id == receipt_id)
            db.query(ItemAssignment).filter(ItemAssignment.receipt_item_id.in_(old_ids.statement)).delete(synchronize_session=False)
            saved = save_corrected_items(receipt_id, payload.items, db)
            db.flush()
            assignments = [AssignedReceiptItem(item_id=item.id, shares=corrected.shares, member_ids=corrected.member_ids)
                           for item, corrected in zip(saved, payload.items)
                           if corrected.shares is not None or corrected.member_ids is not None]
            if not assignments:
                raise HTTPException(status_code=422, detail="Assign at least one receipt item.")
            # Keep an authoritative reviewed total for assignment-only edits.
            # Price/adjustment changes without a new total recompute it.
            new_subtotal = sum((item.line_total for item in saved), Decimal("0.00"))
            if receipt.subtotal != new_subtotal or any(
                field in payload.model_fields_set and getattr(payload, field) != getattr(receipt, field)
                for field in ("tax", "tip", "fees", "discount")
            ):
                receipt.total = None
            receipt.subtotal = None
            for field in ("store", "store_location"):
                if field in payload.model_fields_set:
                    setattr(receipt, field, getattr(payload, field))
            preferred_id = expense.created_by or current_user.id
        else:
            if receipt.status != "read" or receipt.expense_id is not None:
                raise HTTPException(status_code=409, detail="Receipt is not ready for confirmation.")
            assignments = payload.assignments
            preferred_id = current_user.id

        items = (
            db.query(Item)
            .join(Receipt_Item, Receipt_Item.item_id == Item.id)
            .filter(Receipt_Item.receipt_id == receipt_id)
            .all()
        )
        items_by_id = {item.id: item for item in items}
        chosen_ids = [assignment.item_id for assignment in assignments]
        if len(chosen_ids) != len(set(chosen_ids)) or not set(chosen_ids).issubset(items_by_id):
            raise HTTPException(status_code=422, detail="Assignments contain duplicate or foreign item IDs.")

        requested_users = {payload.paid_by}
        totals = defaultdict(lambda: Decimal("0.00"))
        rows = []
        total = Decimal("0.00")
        for assignment in assignments:
            item = items_by_id[assignment.item_id]
            if item.line_total <= 0:
                raise HTTPException(status_code=422, detail="Only positive-priced items can be assigned.")
            if assignment.member_ids is not None:
                requested_users.update(assignment.member_ids)
                even = calculate_splits(item.line_total, assignment.member_ids, preferred_member_id=preferred_id)
                entries = [ItemShare(user_id=uid, amount=share) for uid, share in even["shares"].items() if share > 0]
            else:
                entries = assignment.shares
            users = [entry.user_id for entry in entries]
            if len(users) != len(set(users)):
                raise HTTPException(status_code=422, detail="An item cannot assign the same member twice.")
            subtotal = sum((entry.amount for entry in entries), Decimal("0.00"))
            if subtotal != item.line_total:
                raise HTTPException(status_code=422, detail=f"Shares for item {item.id} do not equal its line total.")
            total += item.line_total
            for entry in entries:
                requested_users.add(entry.user_id)
                totals[entry.user_id] += entry.amount
                rows.append((item.id, entry.user_id, entry.amount))

        if total > MAX_MONEY:
            raise HTTPException(status_code=422, detail="Expense exceeds the supported amount.")

        accepted_users = {
            row.user_id
            for row in db.query(UserGroup.user_id)
            .filter(
                UserGroup.group_id == receipt.group_id,
                UserGroup.invite_status == "accepted",
                UserGroup.user_id.in_(requested_users),
            )
            .all()
        }
        if accepted_users != requested_users:
            raise HTTPException(status_code=422, detail="Payer and assigned users must be accepted group members.")

        if payload.event_id is not None:
            event = db.get(Event, payload.event_id)
            if event is None or event.group_id != receipt.group_id:
                raise HTTPException(status_code=422, detail="Event must belong to the receipt's group.")

        update_amounts(receipt, payload)
        item_subtotal = sum((item.line_total for item in items), Decimal("0.00"))
        try:
            full_total, total, adjusted_shares = allocate_receipt_amount(receipt, item_subtotal, totals, preferred_id)
            # Save the full reviewed receipt total; the expense may exclude items.
            receipt.subtotal = item_subtotal
            receipt.total = full_total
            calculation = calculate_splits(
                total=total,
                member_ids=sorted(totals),
                method="custom",
                values=adjusted_shares,
            )
        except (SplitCalculationError, ValueError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

        # save_expense deliberately does not commit, so all writes below are
        # part of the same transaction as the receipt and balances.
        expense_input = type("ReceiptExpenseData", (), {
            "group_id": receipt.group_id,
            "description": payload.description,
            "amount": total,
            "paid_by": payload.paid_by,
            "category": payload.category,
        })()
        old_people = expense_people(db, expense) if editing else set()
        if editing:
            _remove_splits_and_reverse(expense, db)
            db.flush()
            expense.name = payload.description
            expense.amount = total
            expense.paid_by = payload.paid_by
            if "category" in payload.model_fields_set:
                expense.category = payload.category
            if "event_id" in payload.model_fields_set:
                expense.event_id = payload.event_id
            _save_new_splits(expense, calculation["shares"], db)
        else:
            expense = save_expense(expense_input, calculation["shares"], db, created_by=current_user.id)
            expense.event_id = payload.event_id
            update_balances(receipt.group_id, payload.paid_by, calculation["shares"], db)
        for item_id, user_id, share in rows:
            db.add(ItemAssignment(receipt_item_id=item_id, user_id=user_id, share=share))
        receipt.expense_id = expense.id
        receipt.status = "confirmed"
        record_activity(db, event_type="expense_updated" if editing else "receipt_confirmed",
                        actor_id=current_user.id, group_id=receipt.group_id,
                        involved_ids=old_people | requested_users, resource_id=expense.id,
                        title=expense.name, amount=expense.amount)
        db.commit()
        result = ConfirmationResponse(
            receipt_id=receipt.id,
            expense_id=expense.id,
            status=receipt.status,
            amount=total,
            shares=calculation["shares"],
            excluded_item_ids=sorted(set(items_by_id) - set(chosen_ids)),
        )
        purge_confirmed_picture(receipt_id, db)
        return result
    except Exception:
        db.rollback()
        raise


@router.get("/{receipt_id}/confirmed")
def get_confirmed_receipt_edit(
    receipt_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return a confirmed receipt as an editable payload, including saved item shares."""
    receipt = db.get(Receipt, receipt_id)
    if receipt is None:
        raise HTTPException(status_code=404, detail="Receipt not found.")
    membership = require_group_membership(receipt.group_id, current_user, db)
    expense = db.get(Expense, receipt.expense_id) if receipt.expense_id is not None else None
    if not _may_edit_confirmed(membership, expense, current_user):
        raise HTTPException(status_code=403, detail=EDIT_CONFIRMED_DENIED)
    if receipt.status != "confirmed" or receipt.expense_id is None:
        raise HTTPException(status_code=409, detail="Receipt is not linked to a confirmed expense.")
    if expense is None or expense.group_id != receipt.group_id:
        raise HTTPException(status_code=409, detail="Receipt expense is unavailable.")
    items = db.query(Item).join(Receipt_Item, Receipt_Item.item_id == Item.id).filter(
        Receipt_Item.receipt_id == receipt_id).order_by(Item.position, Item.id).all()
    assignments = defaultdict(list)
    for row in db.query(ItemAssignment).filter(ItemAssignment.receipt_item_id.in_([item.id for item in items])).all():
        assignments[row.receipt_item_id].append({"user_id": row.user_id, "amount": str(row.share)})
    from app.services.receipt_amounts import AMOUNT_FIELDS
    return {
        "receipt_id": receipt.id, "expense_id": expense.id, "group_id": receipt.group_id,
        "description": expense.name, "paid_by": expense.paid_by, "event_id": expense.event_id,
        "category": expense.category, "store": receipt.store, "store_location": receipt.store_location,
        **{field: str(getattr(receipt, field)) if getattr(receipt, field) is not None else None for field in AMOUNT_FIELDS},
        "items": [{"id": item.id, "name": item.name, "quantity": item.quantity,
                   "unit_price": str(item.unit_price), "line_total": str(item.line_total),
                   "shares": assignments[item.id] or None} for item in items],
    }
