"""Separate admin credentials and sessions, aggregate data, and denial auditing."""
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.main import app
from models import Admin_Access_Log, Admin_Users, AdminSession, User, UserSession

PASSWORD = 'GuidePass123!'
LOGIN_ERROR = 'Invalid email or password.'


@pytest.fixture
def accounts():
    suffix = uuid4().hex[:8]
    emails = {name: f'admin-{name}-{suffix}@example.com' for name in ('alice', 'staff', 'new')}
    with TestClient(app) as client:
        created = client.post('/auth/register', json={'email': emails['alice'], 'password': PASSWORD})
        assert created.status_code == 201, created.text
        db = SessionLocal()
        try:
            staff = Admin_Users(email=emails['staff'], password_hash=hash_password(PASSWORD), is_active=True)
            db.add(staff)
            db.commit()
            staff_id = staff.id
        finally:
            db.close()
        try:
            yield {'client': client, 'emails': emails, 'staff_id': staff_id}
        finally:
            db = SessionLocal()
            try:
                ids = [a.id for a in db.query(Admin_Users).filter(Admin_Users.email.in_(emails.values())).all()]
                db.query(Admin_Access_Log).filter(Admin_Access_Log.admin_id.in_(ids)).delete(synchronize_session=False)
                db.query(AdminSession).filter(AdminSession.admin_id.in_(ids)).delete(synchronize_session=False)
                db.query(Admin_Users).filter(Admin_Users.id.in_(ids)).delete(synchronize_session=False)
                ids = [u.id for u in db.query(User).filter(User.email.in_(emails.values())).all()]
                db.query(UserSession).filter(UserSession.user_id.in_(ids)).delete(synchronize_session=False)
                db.query(User).filter(User.id.in_(ids)).delete(synchronize_session=False)
                db.commit()
            finally:
                db.close()


def login(client, path, email, password=PASSWORD):
    return client.post(path, json={'email': email, 'password': password})


def test_every_blocked_admin_path(accounts):
    client, emails = accounts['client'], accounts['emails']
    assert login(client, '/auth/login', emails['alice']).status_code == 200
    assert client.get('/admin/summary').status_code == 403
    client.post('/auth/logout')
    assert client.get('/admin/summary').status_code == 401
    customer = login(client, '/admin/login', emails['alice'])
    wrong = login(client, '/admin/login', emails['staff'], 'WrongPass123!')
    assert customer.status_code == wrong.status_code == 401
    assert customer.json()['detail'] == wrong.json()['detail'] == LOGIN_ERROR
    # An admin does not need a customer record, and cannot log in as a customer.
    assert login(client, '/auth/login', emails['staff']).status_code == 401
    assert login(client, '/admin/login', emails['staff']).status_code == 200
    assert client.get('/admin/me').json()['email'] == emails['staff']
    summary = client.get('/admin/summary')
    assert summary.status_code == 200, summary.text
    assert set(summary.json()) == {'uptime_seconds', 'denied_attempts', 'total_users', 'flagged_issues'}
    assert client.get('/groups/1').status_code == 403
    assert client.get('/auth/me').status_code == 403
    assert client.get('/admin/users/1/expenses').status_code == 403
    rows = client.get('/admin/access-log').json()
    assert '/groups/*' in {r['path'] for r in rows if r['actor_id'] == accounts['staff_id']}
    assert '/admin/summary' in {r['path'] for r in rows if r['actor_id'] is None}
    assert all('user_id' not in row for row in rows)
    # Old frontend logout route revokes the actual admin session too.
    token = client.cookies.get('access_token')
    assert client.post('/auth/logout').status_code == 200
    client.cookies.set('access_token', token)
    assert client.get('/admin/summary').status_code == 401


def test_grant_and_revoke_admin(accounts):
    client, emails = accounts['client'], accounts['emails']
    assert login(client, '/admin/login', emails['staff']).status_code == 200
    payload = {'email': emails['new'], 'password': PASSWORD}
    granted = client.post('/admin/users', json=payload)
    assert granted.status_code == 201, granted.text
    admin_id = granted.json()['id']
    assert 'password_hash' not in granted.json()
    assert client.post('/admin/users', json=payload).status_code == 409
    assert admin_id in {a['id'] for a in client.get('/admin/users').json()}
    with TestClient(app) as other:
        assert login(other, '/admin/login', emails['new']).status_code == 200
        assert other.get('/admin/summary').status_code == 200
        assert client.delete(f'/admin/users/{admin_id}').status_code == 200
        assert other.get('/admin/summary').status_code == 401
        assert login(other, '/admin/login', emails['new']).status_code == 401
    assert client.get('/admin/summary').status_code == 200


def test_user_list_route_is_gone():
    with TestClient(app) as client:
        assert client.get('/users').status_code == 404
