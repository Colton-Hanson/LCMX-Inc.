"""Reviewed receipt totals and cent-exact allocation of receipt-wide adjustments."""
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP

from pydantic import AliasChoices, BaseModel, Field, model_validator

CENT = Decimal('0.01')
MAX_MONEY = Decimal('99999999.99')
AMOUNT_FIELDS = ('subtotal', 'tax', 'tip', 'fees', 'discount', 'total')


class ReceiptAmounts(BaseModel):
    subtotal: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    tax: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    tip: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    fees: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    discount: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2,
                                    validation_alias=AliasChoices('discount', 'discounts'))

    @model_validator(mode='before')
    @classmethod
    def reject_conflicting_discounts(cls, value):
        if isinstance(value, dict) and 'discount' in value and 'discounts' in value:
            left, right = value['discount'], value['discounts']
            if left != right and (left is None or right is None or str(left) != str(right)):
                # Let Pydantic validate individual monetary values; reject ambiguous pairs.
                try:
                    equal = left is not None and right is not None and Decimal(str(left)) == Decimal(str(right))
                except (ArithmeticError, ValueError):
                    equal = False
                if not equal:
                    raise ValueError('discount and discounts must agree when both are provided.')
        return value

    total: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)


def update_amounts(receipt, payload):
    for field in AMOUNT_FIELDS:
        if field in payload.model_fields_set:
            setattr(receipt, field, getattr(payload, field))


def allocate_receipt_amount(receipt, item_subtotal, item_shares, creator_id):
    """Keep item assignments unchanged; allocate the final expense proportionally.

    A reviewed final total is authoritative. With no final total, use the
    item subtotal plus known charges minus the discount. Unassigned items
    and their proportional adjustments remain excluded from the expense.
    """
    if item_subtotal <= 0:
        raise ValueError('Receipt must have a positive item subtotal.')
    if receipt.subtotal is not None and receipt.subtotal != item_subtotal:
        raise ValueError('Reviewed subtotal must equal the sum of receipt items.')
    zero = Decimal('0.00')
    full_total = receipt.total
    if full_total is None:
        full_total = item_subtotal + (receipt.tax or zero) + (receipt.tip or zero) + (receipt.fees or zero) - (receipt.discount or zero)
    if not zero < full_total <= MAX_MONEY:
        raise ValueError('Receipt total must be positive and within the supported amount.')
    included = sum(item_shares.values(), zero)
    amount = (full_total * included / item_subtotal).quantize(CENT, rounding=ROUND_HALF_UP)
    if not zero < amount <= MAX_MONEY:
        raise ValueError('Assigned receipt total must be positive and within the supported amount.')
    shares = {uid: (amount * share / included).quantize(CENT, rounding=ROUND_DOWN)
              for uid, share in item_shares.items()}
    remainder = int((amount - sum(shares.values(), zero)) / CENT)
    priority = sorted(shares, key=lambda uid: (uid != creator_id, uid))
    for uid in priority[:remainder]:
        shares[uid] += CENT
    return full_total, amount, shares
