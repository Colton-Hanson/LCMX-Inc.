"""Activity lists only the expenses and payments the caller is part of."""

from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.db.session import SessionLocal
from app.main import app
from models import Expense, ExpenseSplit, Group, Settlement, Split, User, UserGroup, UserSession

PASSWORD = "GuidePass123!"


def _emails(suffix):
    return [f"activity-{name}-{suffix}@example.com" for name in ("alice", "bob", "dave")]


def _cleanup(emails):
    db = SessionLocal()
    try:
        users = db.query(User).filter(User.email.in_(emails)).all()
        ids = [user.id for user in users]
        if not ids:
            return
        db.query(UserSession).filter(UserSession.user_id.in_(ids)).delete(synchronize_session=False)
        groups = db.query(Group).filter(Group.created_by.in_(ids)).all()
        group_ids = [group.id for group in groups]
        if group_ids:
            expense_ids = [row.id for row in db.query(Expense.id).filter(Expense.group_id.in_(group_ids))]
            if expense_ids:
                split_ids = [
                    row.split_id
                    for row in db.query(ExpenseSplit.split_id).filter(ExpenseSplit.expense_id.in_(expense_ids))
                ]
                db.query(ExpenseSplit).filter(ExpenseSplit.expense_id.in_(expense_ids)).delete(synchronize_session=False)
                if split_ids:
                    db.query(Split).filter(Split.id.in_(split_ids)).delete(synchronize_session=False)
                db.query(Expense).filter(Expense.id.in_(expense_ids)).delete(synchronize_session=False)
            db.query(Settlement).filter(Settlement.group_id.in_(group_ids)).delete(synchronize_session=False)
            db.query(UserGroup).filter(UserGroup.group_id.in_(group_ids)).delete(synchronize_session=False)
            db.query(Group).filter(Group.id.in_(group_ids)).delete(synchronize_session=False)
        db.query(User).filter(User.id.in_(ids)).delete(synchronize_session=False)
        db.commit()
    finally:
        db.close()


@pytest.fixture
def people():
    suffix = uuid4().hex[:8]
    emails = _emails(suffix)
    _cleanup(emails)
    with TestClient(app) as client:
        ids = {}
        for name, email in zip(("alice", "bob", "dave"), emails):
            created = client.post("/auth/register", json={"email": email, "password": PASSWORD})
            assert created.status_code == 201, created.text
            ids[name] = created.json()["id"]
        db = SessionLocal()
        try:
            group = Group(name="Road Trip", group_type="outing", created_by=ids["alice"])
            db.add(group)
            db.flush()
            for name in ("alice", "bob"):
                db.add(UserGroup(user_id=ids[name], group_id=group.id, invite_status="accepted", is_admin=(name == "alice")))
            expense = Expense(group_id=group.id, name="Groceries", amount=Decimal("20.00"), paid_by=ids["alice"])
            db.add(expense)
            db.flush()
            bob_share = Split(user_id=ids["bob"], amount=Decimal("10.00"))
            db.add(bob_share)
            db.flush()
            db.add(ExpenseSplit(expense_id=expense.id, split_id=bob_share.id))
            db.add(Settlement(
                group_id=group.id,
                paid_by=ids["bob"],
                recipient=ids["alice"],
                amount=Decimal("4.00"),
                recorded_by=ids["bob"],
                settlement_time=datetime.now(timezone.utc).replace(tzinfo=None),
            ))
            db.commit()
        finally:
            db.close()
        yield {"client": client, "emails": dict(zip(("alice", "bob", "dave"), emails))}
    _cleanup(emails)


def _rows(client, email):
    assert client.post("/auth/login", json={"email": email, "password": PASSWORD}).status_code == 200
    response = client.get("/activity")
    assert response.status_code == 200, response.text
    client.post("/auth/logout")
    return response.json()


def test_activity_is_private_to_the_people_involved(people):
    client = people["client"]
    for name in ("alice", "bob"):
        kinds = {row["kind"] for row in _rows(client, people["emails"][name])}
        assert kinds == {"expense", "settlement"}
    assert _rows(client, people["emails"]["dave"]) == []
