"""Confirmed receipt edits, deletion, permissions and balance rollback."""
from decimal import Decimal
from fastapi.testclient import TestClient
from app.api.dependencies import get_current_user
from app.main import app
from models import Balance, Expense, Item, ItemAssignment, Receipt, UserGroup
from test_receipt_confirmation import scenario, send


def prepare(s):
    db = s['db']
    db.get(UserGroup, (s['alice'].id, s['group'].id)).is_admin = True
    db.commit()
    response = send(s)
    assert response.status_code == 201, response.text
    return TestClient(app), response.json()['expense_id'], f"/receipts/{s['receipt'].id}/confirmed"


def test_confirmed_receipt_edit_and_delete(scenario):
    s = scenario
    db = s['db']
    client, expense_id, path = prepare(s)
    response = client.get(path)
    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload['expense_id'] == expense_id
    assert len(payload['items'][0]['shares']) == 2
    old_soda = s['soda'].id
    payload.update(description='Corrected dinner', store='Actual store', subtotal='24.00', tax='2.40', total='26.40')
    payload['items'] = [
        {'id':s['pizza'].id, 'name':'Pizza', 'quantity':1, 'unit_price':'20.00', 'member_ids':[s['alice'].id,s['bob'].id]},
        {'name':'Drink', 'quantity':1, 'unit_price':'4.00', 'member_ids':[s['bob'].id]},
    ]
    edited = client.put(path, json=payload)
    assert edited.status_code == 200, edited.text
    assert edited.json()['expense_id'] == expense_id
    assert edited.json()['amount'] == '26.40'
    assert edited.json()['shares'][str(s['bob'].id)] == '15.40'
    assert db.get(Expense, expense_id).name == 'Corrected dinner'
    assert db.get(Item, old_soda) is None
    assert db.get(Receipt, s['receipt'].id).store == 'Actual store'
    pair = db.query(Balance).filter_by(group_id=s['group'].id).one()
    assert pair.debt == Decimal('15.40')
    deleted = client.delete(f'/expenses/{expense_id}')
    assert deleted.status_code == 200, deleted.text
    assert db.get(Expense, expense_id) is None
    assert db.get(Receipt, s['receipt'].id).expense_id is None
    assert db.get(Receipt, s['receipt'].id).status == 'abandoned'
    assert db.query(ItemAssignment).filter_by(receipt_item_id=s['pizza'].id).count() == 0
    assert db.query(Balance).filter_by(group_id=s['group'].id).one().debt == Decimal('0.00')


def test_confirmed_edit_permission_and_rollback(scenario):
    s = scenario
    db = s['db']
    client, expense_id, path = prepare(s)
    payload = client.get(path).json()
    app.dependency_overrides[get_current_user] = lambda: s['bob']
    assert client.get(path).status_code == 403
    assert client.put(path, json=payload).status_code == 403
    assert client.delete(f'/expenses/{expense_id}').status_code == 403
    app.dependency_overrides[get_current_user] = lambda: s['alice']
    payload['items'][0]['unit_price'] = '99.00'  # old shares are now invalid
    assert client.put(path, json=payload).status_code == 422
    assert db.get(Expense, expense_id).amount == Decimal('18.00')
    assert db.get(Item, s['pizza'].id).unit_price == Decimal('12.00')
    assert db.query(ItemAssignment).filter_by(receipt_item_id=s['pizza'].id).count() == 2
    assert db.query(Balance).filter_by(group_id=s['group'].id).one().debt == Decimal('12.00')
    assert client.get(f"/receipts/{s['receipt'].id}/picture").status_code == 404
