"""Receipt IDs and creator metadata on the existing expense/balance APIs."""
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.main import app
from test_receipt_confirmation import scenario, send
from models import UserGroup


def test_receipt_linkage_and_creator(scenario):
    db = scenario['db']
    alice, bob, group = scenario['alice'], scenario['bob'], scenario['group']
    db.get(UserGroup, (alice.id, group.id)).is_admin = True
    db.commit()
    confirmed = send(scenario, actor='bob')
    assert confirmed.status_code == 201, confirmed.text
    receipt_id, expense_id = confirmed.json()['receipt_id'], confirmed.json()['expense_id']
    app.dependency_overrides[get_current_user] = lambda: alice
    app.dependency_overrides[get_db] = lambda: db
    with TestClient(app) as client:
        made = client.post('/expenses', json={
            'group_id': group.id, 'description': 'Manual', 'amount': '10.00',
            'paid_by': bob.id, 'participant_ids': [alice.id, bob.id],
        })
        assert made.status_code == 201, made.text
        assert made.json()['created_by'] == alice.id
        listed = client.get(f'/groups/{group.id}/expenses')
        assert listed.status_code == 200
        rows = {row['id']: row for row in listed.json()}
        scanned = rows[expense_id]
        assert scanned['receipt_id'] == receipt_id
        assert scanned['is_receipt_linked'] is True
        assert scanned['created_by'] == bob.id
        assert scanned['can_edit'] is True and scanned['can_delete'] is True
        manual = rows[made.json()['id']]
        assert manual['receipt_id'] is None and manual['can_edit'] is True
        balances = client.get('/balances')
        assert balances.status_code == 200
        details = {row['id']: row for pair in balances.json()['group_balances'] for row in pair['expenses']}
        assert details[expense_id]['receipt_id'] == receipt_id
        app.dependency_overrides[get_current_user] = lambda: bob
        rows = client.get(f'/groups/{group.id}/expenses').json()
        # Dec 6 rule: the person who made an expense may edit it, scanned or typed; delete stays admin-only.
        # Bob made the scanned expense, Alice made the manual one.
        assert all(not row['can_delete'] for row in rows)
        assert {row['id']: row['can_edit'] for row in rows} == {expense_id: True, made.json()['id']: False}
