from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.services.receipt_amounts import ReceiptAmounts, update_amounts
from models import Receipt


def test_discount_database_and_api_aliases():
    receipt = Receipt(discounts=Decimal('2.50'))
    assert receipt.discount == Decimal('2.50')
    payload = ReceiptAmounts(discounts='3.25')
    assert payload.model_fields_set == {'discount'}
    update_amounts(receipt, payload)
    assert receipt.discounts == Decimal('3.25')
    assert payload.model_dump()['discount'] == Decimal('3.25')
    assert 'discount' not in Receipt.__table__.columns
    assert 'discounts' in Receipt.__table__.columns


def test_discount_alias_conflicts_rejected():
    with pytest.raises(ValidationError):
        ReceiptAmounts(discount='1.00', discounts='2.00')
    assert ReceiptAmounts(discount='1.00', discounts='1.0').discount == Decimal('1.00')
