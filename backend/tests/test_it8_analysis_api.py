"""Exercise the analysis route with real SQL queries on an isolated database."""
from datetime import datetime, timezone
from decimal import Decimal
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies import get_current_user
from app.api.routes.analysis import router
from app.db.session import get_db
from models import Base, Expense, ExpenseSplit, Group, Receipt, Split, User, UserGroup


@pytest.fixture
def analysis_client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    tables = [m.__table__ for m in (User, Group, UserGroup, Expense, Split, ExpenseSplit, Receipt)]
    Base.metadata.create_all(engine, tables=tables)
    with Session(engine) as db:
        db.add_all([User(id=i, name=name, email=f"{i}@example.test", password_hash="fake")
                    for i, name in [(1, "Alex"), (2, "Blake"), (3, "Outsider")]])
        db.add_all([Group(id=1, name="Home", group_type="roommate", created_by=1),
                    Group(id=2, name="Other", group_type="roommate", created_by=3)])
        db.add_all([UserGroup(user_id=1, group_id=1, invite_status="accepted", split_percentage=Decimal("60")),
                    UserGroup(user_id=2, group_id=1, invite_status="accepted", split_percentage=Decimal("40")),
                    UserGroup(user_id=3, group_id=2, invite_status="accepted")])
        for i, day, amount, payer, group in [(1, 3, 30, 1, 1), (2, 10, 70, 2, 1), (3, 25, 50, 1, 1), (4, 10, 999, 3, 2)]:
            db.add(Expense(id=i, name="Purchase", amount=amount, group_id=group, paid_by=payer,
                           category="food", created_at=datetime(2026, 11, day, tzinfo=timezone.utc)))
            for uid in ([1, 2] if group == 1 else [3]):
                sid = i * 10 + uid
                db.add(Split(id=sid, user_id=uid, amount=Decimal(amount) / (2 if group == 1 else 1)))
                db.add(ExpenseSplit(expense_id=i, split_id=sid))
        for i, expense_id, store, status in [(1, 1, "Coffee Shop", "confirmed"), (2, 2, "coffee shop", "confirmed"),
                                             (3, None, "Draft", "read"), (4, 4, "Private", "confirmed")]:
            db.add(Receipt(id=i, group_id=2 if i == 4 else 1, uploader=3 if i == 4 else 1,
                           expense_id=expense_id, store=store, status=status, file_type="jpg", size=1))
        db.commit()
    app = FastAPI()
    app.include_router(router)
    who = {"id": 1}
    def override_db():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=who["id"])
    with TestClient(app) as client:
        yield client, who
    engine.dispose()


def test_analysis_metrics_and_date_range(analysis_client):
    client, _ = analysis_client
    url = "/groups/1/analysis"
    response = client.get(url, params={"start_date": "2026-11-01", "end_date": "2026-11-10"})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["total"] == "100.00"
    assert data["expense_count"] == 2
    assert data["category_totals"] == {"food": "100.00"}
    assert data["member_metrics"][0] == {"user_id": 1, "name": "Alex", "paid_amount": "30.00",
        "share_amount": "50.00", "paid_percentage": "30.00", "share_percentage": "50.00", "configured_percentage": "60.00"}
    assert data["member_metrics"][1]["paid_amount"] == "70.00"
    assert data["store_metrics"] == [{"store": "Coffee Shop", "visits": 2, "total": "100.00", "average_spend": "50.00"}]
    assert client.get(url, params={"start_month": "2026-11"}).json()["total"] == "150.00"


def test_analysis_empty_invalid_and_private(analysis_client):
    client, who = analysis_client
    url = "/groups/1/analysis"
    response = client.get(url, params={"start_month": "2026-12"})
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == "0.00" and data["store_metrics"] == []
    assert data["member_metrics"][0]["paid_percentage"] is None
    for params in [{}, {"start_date": "2026-01-01", "end_date": "2027-01-01"},
                   {"start_date": "2026-11-10"}, {"start_month": "2026-11", "start_date": "2026-11-01", "end_date": "2026-11-10"}]:
        assert client.get(url, params=params).status_code == 422
    who["id"] = 3
    assert client.get(url, params={"start_month": "2026-11"}).status_code == 403
