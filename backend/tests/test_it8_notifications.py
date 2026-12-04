"""Private activity, notification preferences and mark-as-read integration."""
from fastapi.testclient import TestClient
from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.main import app
from models import UserGroup
from test_expense_integration import data


def test_expense_activity_and_notifications(data):
    db, alice, bob, outsider, group = (data[key] for key in ('db', 'alice', 'bob', 'charlie', 'group'))
    db.get(UserGroup, (alice.id, group.id)).is_admin = True
    db.commit()
    app.dependency_overrides[get_db] = lambda: db
    actor = [alice]
    app.dependency_overrides[get_current_user] = lambda: actor[0]
    payload = dict(group_id=group.id, description='Dinner', amount='20.00', paid_by=alice.id,
                   participant_ids=[alice.id, bob.id])
    try:
        with TestClient(app) as client:
            created = client.post('/expenses', json=payload)
            assert created.status_code == 201, created.text
            expense_id = created.json()['id']
            assert client.get('/notifications').json() == []
            actor[0] = bob
            notice = client.get('/notifications').json()[0]
            assert notice['event_type'] == 'expense_created'
            assert notice['resource_id'] == expense_id
            assert len(client.get('/activity').json()) == 1
            assert client.get('/notifications/unread-count').json() == {'unread_count': 1}
            actor[0] = outsider
            assert client.get('/activity').json() == []
            assert client.get('/notifications').json() == []
            assert client.put(f"/notifications/{notice['id']}/read").status_code == 404
            actor[0] = bob
            assert client.put(f"/notifications/{notice['id']}/read").status_code == 200
            assert client.get('/notifications/unread-count').json() == {'unread_count': 0}
            bob.notify_new_expense = False
            db.commit()
            actor[0] = alice
            payload['description'] = 'Corrected dinner'
            assert client.put(f'/expenses/{expense_id}', json=payload).status_code == 200
            assert client.delete(f'/expenses/{expense_id}').status_code == 200
            actor[0] = bob
            history = client.get('/activity').json()
            assert {r['event_type'] for r in history} == {'expense_created', 'expense_updated', 'expense_deleted'}
            assert len(client.get('/notifications').json()) == 1
            assert client.put('/notifications/read-all').json() == {'marked_read': 0}
    finally:
        app.dependency_overrides.clear()


def test_membership_invitation_and_removal_notifications(data):
    db, alice, bob, outsider, group = (data[key] for key in ('db', 'alice', 'bob', 'charlie', 'group'))
    db.get(UserGroup, (alice.id, group.id)).is_admin = True
    db.commit()
    app.dependency_overrides[get_db] = lambda: db
    actor = [alice]
    app.dependency_overrides[get_current_user] = lambda: actor[0]
    try:
        with TestClient(app) as client:
            assert client.post(f'/groups/{group.id}/invitations', json={'email': outsider.email}).status_code == 201
            actor[0] = outsider
            assert client.get('/notifications').json()[0]['event_type'] == 'group_invited'
            assert client.post(f'/groups/{group.id}/invitations/accept').status_code == 200
            assert client.put('/notifications/read-all').json() == {'marked_read': 1}
            actor[0] = alice
            assert client.delete(f'/groups/{group.id}/members/{outsider.id}').status_code == 200
            actor[0] = outsider
            assert client.get('/notifications/unread-count').json() == {'unread_count': 1}
            assert client.get('/notifications').json()[0]['event_type'] == 'member_removed'
            actor[0] = bob
            assert client.get('/notifications').json() == []
            assert {r['event_type'] for r in client.get('/activity').json()} == {'member_joined'}
    finally:
        app.dependency_overrides.clear()
