import os
import time
from decimal import Decimal
from unittest.mock import Mock, patch

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.api.dependencies import get_current_user
from app.api.routes.admin import require_site_admin
from app.api.routes.receipt_management import _delete_picture
from app.main import app
from app.schemas.expenses import ExpenseCreate
from app.services.receipt_cleanup import RETENTION_SECONDS, cleanup_expired_pictures
from models import Receipt, Receipt_Item
from test_receipt_management import scenario
from test_receipt_item_editing import editing_client, line


# Intentional public/signed-token endpoints. Every other customer/admin API route
# must declare its respective authentication dependency.
PUBLIC = {('GET', '/'), ('GET', '/health'), ('GET', '/api/docs'),
          ('POST', '/auth/login'), ('POST', '/auth/register'), ('POST', '/auth/logout'),
          ('POST', '/admin/login'), ('POST', '/profile/email-change/confirm')}


def test_protected_routes_declare_authentication():
    for route in app.routes:
        if not isinstance(route, APIRoute):
            continue
        for method in route.methods:
            if (method, route.path) in PUBLIC:
                continue
            dependency = require_site_admin if route.path.startswith('/admin/') else get_current_user
            assert dependency in {d.call for d in route.dependant.dependencies}, route.path


def test_validation_does_not_echo_secret():
    secret = 'private-no-uppercase-or-symbol'
    response = TestClient(app).post('/auth/register', json={'email': 'invalid', 'password': secret})
    assert response.status_code == 422
    assert secret not in response.text
    assert all('input' not in error and 'ctx' not in error for error in response.json()['detail'])


def test_expense_amount_fits_numeric_column():
    data = dict(group_id=1, description='Test', paid_by=1, participant_ids=[1])
    assert ExpenseCreate(amount='99999999.99', **data).amount == Decimal('99999999.99')
    with pytest.raises(ValidationError):
        ExpenseCreate(amount='100000000.00', **data)


def test_receipt_price_correction_invalidates_stale_total(editing_client):
    ctx = editing_client
    ctx.receipt.subtotal = Decimal('4.25')
    ctx.receipt.total = Decimal('5.25')
    ctx.receipt.tax = Decimal('1.00')
    response = ctx.client.put('/receipts/321/items', json={'items': [line('Milk', 1, '5.25', 8)]})
    assert response.status_code == 200, response.text
    assert ctx.receipt.total is None
    assert ctx.receipt.subtotal == Decimal('5.25')
    assert ctx.receipt.tax == Decimal('1.00')


def test_receipt_name_correction_preserves_reviewed_total(editing_client):
    ctx = editing_client
    ctx.receipt.subtotal = Decimal('4.25')
    ctx.receipt.total = Decimal('5.25')
    response = ctx.client.put('/receipts/321/items', json={'items': [line('Renamed', 1, '4.25', 8)]})
    assert response.status_code == 200, response.text
    assert ctx.receipt.total == Decimal('5.25')


@pytest.mark.parametrize('receipt_status,age_days,deleted', [
    ('read', 8, True), ('uploaded', 8, True), ('read', 6, False),
    ('reading', 8, False), ('confirmed', 8, False),
])
def test_expiry_preserves_records(scenario, receipt_status, age_days, deleted):
    s = scenario
    db, receipt, photo = s['db'], s['receipt'], s['photo']
    receipt_id = receipt.id
    receipt.status = receipt_status
    db.commit()
    now = time.time()
    age = now - age_days * 86400
    os.utime(photo, (age, age))
    result = _delete_picture(receipt_id, None, db, expiry_cutoff=now - RETENTION_SECONDS)
    saved = db.get(Receipt, receipt_id)
    assert bool(result) is deleted
    assert photo.exists() is not deleted
    assert (saved.file_path is None) is deleted
    assert saved.status == ('abandoned' if deleted and receipt_status == 'uploaded' else receipt_status)
    assert db.query(Receipt_Item).filter_by(receipt_id=receipt_id).count() == 1


def test_cleanup_continues_after_failure():
    db = Mock()
    db.query.return_value.filter.return_value.all.return_value = [(1,), (2,), (3,)]
    with patch('app.services.receipt_cleanup._delete_picture', side_effect=[True, OSError('failed'), None]) as remove:
        result = cleanup_expired_pictures(db, now=RETENTION_SECONDS + 100)
    assert result == {'deleted': 1, 'skipped': 1, 'failed': 1}
    assert all(call.kwargs['expiry_cutoff'] == 100 for call in remove.call_args_list)
