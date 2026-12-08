"""Sprint 8 versioned budgets: permissions, progress, and expense non-blocking."""
from datetime import datetime, date, timezone, timedelta
from decimal import Decimal
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, or_
from sqlalchemy.orm import sessionmaker

from app.api.dependencies import get_current_user
from app.db.session import engine, get_db
from app.main import app
from app.api.routes.budgets import bounds, GoalChange
from models import Budget, BudgetItem, Expense, ExpenseSplit, Group, Split, User, UserGroup, Balance

TEST_ENGINE = create_engine(engine.url.set(database="shared_expense_sprint4_test"))
TestSession = sessionmaker(bind=TEST_ENGINE, autoflush=False, autocommit=False)


@pytest.fixture
def budget_group():
    ids = {}
    with TestSession() as db:
        suffix = uuid4().hex
        for role in ("admin", "member", "outsider"):
            user = User(email=f"budget-{role}-{suffix}@example.test", password_hash="fake-hash")
            db.add(user)
            db.flush()
            ids[role] = user.id
        group = Group(name="Budget test", group_type="roommate", created_by=ids["admin"])
        db.add(group)
        db.flush()
        group_id = group.id
        for role in ("admin", "member"):
            db.add(UserGroup(user_id=ids[role], group_id=group_id,
                             invite_status="accepted", is_admin=(role == "admin")))
        db.commit()

    who = {"id": ids["admin"]}

    def session_override():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = session_override
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=who["id"])
    try:
        with TestClient(app) as client:
            yield client, group_id, ids, who
    finally:
        app.dependency_overrides.pop(get_db, None)
        app.dependency_overrides.pop(get_current_user, None)
        with TestSession() as db:
            budget_ids = [x[0] for x in db.query(Budget.id).filter(or_(Budget.group_id == group_id, Budget.user_id.in_(ids.values()))).all()]
            if budget_ids:
                db.query(BudgetItem).filter(BudgetItem.budget_id.in_(budget_ids)).delete(synchronize_session=False)
                db.query(Budget).filter(Budget.id.in_(budget_ids)).delete(synchronize_session=False)
            expense_ids = [x[0] for x in db.query(Expense.id).filter(Expense.group_id == group_id).all()]
            if expense_ids:
                split_ids = [x[0] for x in db.query(ExpenseSplit.split_id).filter(
                    ExpenseSplit.expense_id.in_(expense_ids)).all()]
                db.query(ExpenseSplit).filter(ExpenseSplit.expense_id.in_(expense_ids)).delete(synchronize_session=False)
                if split_ids:
                    db.query(Split).filter(Split.id.in_(split_ids)).delete(synchronize_session=False)
                db.query(Expense).filter(Expense.id.in_(expense_ids)).delete(synchronize_session=False)
            db.query(Balance).filter(Balance.group_id == group_id).delete(synchronize_session=False)
            db.query(UserGroup).filter(UserGroup.group_id == group_id).delete(synchronize_session=False)
            db.query(Group).filter(Group.id == group_id).delete(synchronize_session=False)
            db.query(User).filter(User.id.in_(ids.values())).delete(synchronize_session=False)
            db.commit()


def goal_url(group_id, month, category="food"):
    return f"/groups/{group_id}/budgets/{month}/goals/{category}"


def test_budget_validation():
    assert bounds("2026-02") == (date(2026, 2, 1), date(2026, 2, 28))
    from fastapi import HTTPException
    with pytest.raises(HTTPException):
        bounds("2026-13")
    from pydantic import ValidationError
    with pytest.raises(ValidationError):
        GoalChange(limit_amount="1.234", effective_on=date(2026, 12, 1))
    with pytest.raises(ValidationError):
        GoalChange(limit_amount=1.5, effective_on=date(2026, 12, 1))


def test_group_budget_access(budget_group):
    client, group_id, ids, who = budget_group
    period = "2027-01"
    who["id"] = ids["outsider"]
    assert client.get(f"/groups/{group_id}/budgets/{period}").status_code == 403
    assert client.put(goal_url(group_id, period), json={"limit_amount": "75", "effective_on": "2027-01-01"}).status_code == 403
    who["id"] = ids["member"]
    assert client.get(f"/groups/{group_id}/budgets/{period}").status_code == 200
    assert client.put(goal_url(group_id, period), json={"limit_amount": "75", "effective_on": "2027-01-01"}).status_code == 403


def test_exceeded_budget_never_blocks_expense(budget_group):
    client, group_id, ids, who = budget_group
    # New budget in current month, with goal active since the first day.
    today = datetime.now(timezone.utc).date()
    period = today.strftime("%Y-%m")
    first = today.replace(day=1)
    created = client.put(goal_url(group_id, period), json={
        "limit_amount": "5.00", "effective_on": first.isoformat(),
    })
    assert created.status_code == 200, created.text
    expense = client.post("/expenses", json={
        "group_id": group_id, "description": "Dinner", "amount": "20.00",
        "paid_by": ids["admin"], "participant_ids": [ids["admin"]], "category": "food",
    })
    assert expense.status_code == 201, expense.text
    result = client.get(f"/groups/{group_id}/budgets/{period}?as_of={today.isoformat()}")
    assert result.status_code == 200, result.text
    goal = result.json()["goals"]["food"]
    assert goal["spent_since_effective_on"] == "20.00"
    assert goal["over_budget"] is True
    assert goal["remaining"] == "-15.00"


def test_revisions_preserve_history_and_are_forward_effective(budget_group):
    client, group_id, ids, who = budget_group
    today = datetime.now(timezone.utc).date()
    next_month = (today.replace(day=28) + timedelta(days=4)).replace(day=1)
    period = next_month.strftime("%Y-%m")
    first = next_month
    second = next_month.replace(day=2)
    first_response = client.put(goal_url(group_id, period, "overall"), json={
        "limit_amount": "100.00", "effective_on": first.isoformat(),
    })
    assert first_response.status_code == 200, first_response.text
    second_response = client.put(goal_url(group_id, period, "overall"), json={
        "limit_amount": "150.00", "effective_on": second.isoformat(),
    })
    assert second_response.status_code == 200, second_response.text
    original = client.get(f"/groups/{group_id}/budgets/{period}?as_of={first.isoformat()}").json()
    revised = client.get(f"/groups/{group_id}/budgets/{period}?as_of={second.isoformat()}").json()
    assert original["goals"]["overall"]["limit_amount"] == "100.00"
    assert revised["goals"]["overall"]["limit_amount"] == "150.00"
    assert len(revised["history"]) == 2
    again = client.put(goal_url(group_id, period, "overall"), json={
        "limit_amount": "999.00", "effective_on": second.isoformat(),
    })
    assert again.status_code == 409


def test_mid_month_edit_rescores_the_whole_month(budget_group):
    """Spending before the new effective day still counts against the new limit."""
    client, group_id, ids, who = budget_group
    today = datetime.now(timezone.utc).date()
    next_month = (today.replace(day=28) + timedelta(days=4)).replace(day=1)
    period = next_month.strftime("%Y-%m")
    first = next_month
    second = next_month.replace(day=2)
    opened = client.put(goal_url(group_id, period), json={
        "limit_amount": "100.00", "effective_on": first.isoformat(),
    })
    assert opened.status_code == 200, opened.text
    expense = client.post("/expenses", json={
        "group_id": group_id, "description": "Groceries", "amount": "40.00",
        "paid_by": ids["admin"], "participant_ids": [ids["admin"]], "category": "food",
    })
    assert expense.status_code == 201, expense.text
    # The API stamps created_at as now. Move it to day 1 so it sits before the edit.
    with TestSession() as db:
        row = db.get(Expense, expense.json()["id"])
        row.created_at = datetime.combine(first, datetime.min.time(), tzinfo=timezone.utc)
        db.commit()
    revised = client.put(goal_url(group_id, period), json={
        "limit_amount": "30.00", "effective_on": second.isoformat(),
    })
    assert revised.status_code == 200, revised.text
    later = client.get(f"/groups/{group_id}/budgets/{period}?as_of={second.isoformat()}")
    assert later.status_code == 200, later.text
    goal = later.json()["goals"]["food"]
    assert goal["limit_amount"] == "30.00"
    assert goal["spent_since_effective_on"] == "40.00"
    assert goal["over_budget"] is True
    assert goal["remaining"] == "-10.00"
    earlier = client.get(f"/groups/{group_id}/budgets/{period}?as_of={first.isoformat()}").json()
    assert earlier["goals"]["food"]["limit_amount"] == "100.00"
    assert earlier["goals"]["food"]["spent_since_effective_on"] == "40.00"
    assert earlier["goals"]["food"]["over_budget"] is False


def test_edits_cannot_be_backdated(budget_group):
    client, group_id, ids, who = budget_group
    today = datetime.now(timezone.utc).date()
    last_month = today.replace(day=1) - timedelta(days=1)
    first = last_month.replace(day=1)
    second = first.replace(day=2)
    period = first.strftime("%Y-%m")
    made = client.put(goal_url(group_id, period), json={
        "limit_amount": "20.00", "effective_on": first.isoformat(),
    })
    assert made.status_code == 200, made.text
    backdated = client.put(goal_url(group_id, period), json={
        "limit_amount": "30.00", "effective_on": second.isoformat(),
    })
    assert backdated.status_code == 422


def test_budget_rejects_date_outside_month(budget_group):
    client, group_id, ids, who = budget_group
    assert client.put(goal_url(group_id, "2027-01"), json={
        "limit_amount": "10.00", "effective_on": "2027-02-01",
    }).status_code == 422
    assert client.put(goal_url(group_id, "2027-01", "x" * 31), json={
        "limit_amount": "10.00", "effective_on": "2027-01-01",
    }).status_code == 422


def test_custom_personal_and_per_member_goals(budget_group):
    client, group_id, ids, who = budget_group
    today = datetime.now(timezone.utc).date()
    period = today.strftime("%Y-%m")
    change = {"limit_amount": "15.00", "effective_on": today.replace(day=1).isoformat()}
    personal = f"/budgets/me/{period}"
    assert client.put(personal + "/goals/pet%20care", json=change).status_code == 200
    group_goal = client.put(goal_url(group_id, period, "Pet%20Care"), json={**change, "per_person": True})
    assert group_goal.status_code == 200, group_goal.text
    response = client.post("/expenses", json={
        "group_id": group_id, "description": "Pet supplies", "amount": "40.00",
        "paid_by": ids["admin"], "participant_ids": [ids["admin"], ids["member"]],
        "category": "Pet Care",
    })
    assert response.status_code == 201, response.text
    goal = client.get(f"/groups/{group_id}/budgets/{period}").json()["goals"]["pet care"]
    assert goal["per_person"] is True
    assert goal["total_limit_amount"] == "30.00"
    assert goal["member_progress"][str(ids["admin"])]["spent_since_effective_on"] == "20.00"
    assert goal["member_progress"][str(ids["member"])]["over_budget"] is True
    snapshot = client.get(personal).json()
    assert snapshot["goals"]["pet care"]["spent_since_effective_on"] == "20.00"
    who["id"] = ids["member"]
    assert client.get(personal).json()["goals"] == {}
    who["id"] = ids["outsider"]
    snapshot = client.get(personal).json()
    assert snapshot["goals"] == {}
    assert snapshot["spent_this_month"] == "0.00"
