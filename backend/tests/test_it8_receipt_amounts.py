from decimal import Decimal as D
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.services.receipt_amounts import ReceiptAmounts, allocate_receipt_amount, update_amounts
from app.services.split_calculator import calculate_splits


def amounts(**kwargs):
    return SimpleNamespace(**ReceiptAmounts(**kwargs).model_dump())


def test_receipt_total_distributes_tax_tip_and_discount():
    receipt = amounts(subtotal='30', tax='3', tip='6', discount='1', fees='1')
    full, total, shares = allocate_receipt_amount(receipt, D('30'), {1:D('20'), 2:D('10')}, 1)
    assert (full, total, shares) == (D('39'), D('39'), {1:D('26'), 2:D('13')})


def test_reviewed_total_is_authoritative_and_excluded_items_are_not_charged():
    full, total, shares = allocate_receipt_amount(amounts(total='39'), D('30'), {2:D('10')}, 1)
    assert (full, total, shares) == (D('39'), D('13'), {2:D('13')})


def test_creator_gets_rounding_cent_and_custom_splits_are_unchanged():
    _, total, shares = allocate_receipt_amount(amounts(total='3.01'), D('2'), {1:D('1'), 2:D('1')}, 2)
    assert total == D('3.01') and shares == {1:D('1.50'), 2:D('1.51')}
    assert calculate_splits('0.03', [1,2], preferred_member_id=2)['shares'] == {1:D('0.01'),2:D('0.02')}
    assert calculate_splits('0.03', [1,2], 'custom', {1:'0.02',2:'0.01'}, preferred_member_id=2)['shares'] == {1:D('0.02'),2:D('0.01')}
    assert calculate_splits('0.03', [1,2], 'percentage', {1:'50',2:'50'}, preferred_member_id=2)['shares'] == {1:D('0.01'),2:D('0.02')}


def test_invalid_total_and_partial_updates():
    receipt = amounts(total='9', tax='1')
    update_amounts(receipt, ReceiptAmounts(tip='2'))
    assert receipt.total == D('9') and receipt.tax == D('1') and receipt.tip == D('2')
    with pytest.raises(ValueError):
        allocate_receipt_amount(amounts(subtotal='11'), D('10'), {1:D('10')}, 1)
    with pytest.raises(ValidationError):
        ReceiptAmounts(tax='-1')
