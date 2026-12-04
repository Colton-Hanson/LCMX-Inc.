"""Site admin sees counts only. Crossing into the other side is refused and logged."""

from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.db.session import SessionLocal
from app.main import app
from models import AdminAccessLog, SiteAdmin, User, UserSession

PASSWORD = "GuidePass123!"
LOGIN_ERROR = "Invalid email or password."


def _cleanup(emails):
    db = SessionLocal()
    try:
        users = db.query(User).filter(User.email.in_(emails)).all()
        ids = [user.id for user in users]
        if not ids:
            return
        db.query(AdminAccessLog).filter(AdminAccessLog.actor_id.in_(ids)).delete(synchronize_session=False)
        db.query(SiteAdmin).filter(SiteAdmin.user_id.in_(ids)).delete(synchronize_session=False)
        db.query(UserSession).filter(UserSession.user_id.in_(ids)).delete(synchronize_session=False)
        db.query(User).filter(User.id.in_(ids)).delete(synchronize_session=False)
        db.commit()
    finally:
        db.close()


@pytest.fixture
def accounts():
    suffix = uuid4().hex[:8]
    emails = {
        "alice": f"admin-alice-{suffix}@example.com",
        "staff": f"admin-staff-{suffix}@example.com",
    }
    _cleanup(list(emails.values()))
    with TestClient(app) as client:
        ids = {}
        for name, email in emails.items():
            created = client.post("/auth/register", json={"email": email, "password": PASSWORD})
            assert created.status_code == 201, created.text
            ids[name] = created.json()["id"]
        db = SessionLocal()
        try:
            db.add(SiteAdmin(user_id=ids["staff"]))
            db.commit()
        finally:
            db.close()
        yield {"client": client, "emails": emails, "ids": ids}
    _cleanup(list(emails.values()))


def test_every_blocked_admin_path(accounts):
    client = accounts["client"]
    alice = accounts["emails"]["alice"]
    staff = accounts["emails"]["staff"]

    assert client.post("/auth/login", json={"email": alice, "password": PASSWORD}).status_code == 200
    refused = client.get("/admin/summary")
    assert refused.status_code == 403
    client.post("/auth/logout")

    customer_on_admin_login = client.post("/admin/login", json={"email": alice, "password": PASSWORD})
    wrong_password = client.post("/admin/login", json={"email": staff, "password": "WrongPass123!"})
    assert customer_on_admin_login.status_code == 401
    assert wrong_password.status_code == 401
    assert customer_on_admin_login.json()["detail"] == wrong_password.json()["detail"] == LOGIN_ERROR

    assert client.post("/admin/login", json={"email": staff, "password": PASSWORD}).status_code == 200
    summary = client.get("/admin/summary")
    assert summary.status_code == 200, summary.text
    body = summary.json()
    assert set(body) == {"uptime_seconds", "denied_attempts", "total_users", "flagged_issues"}
    assert body["flagged_issues"] == 0
    assert "email" not in body

    assert client.get("/groups/1").status_code == 403
    log = client.get("/admin/access-log")
    assert log.status_code == 200, log.text
    paths = {row["path"] for row in log.json() if row["actor_id"] in accounts["ids"].values()}
    assert "/admin/summary" in paths
    assert "/groups/1" in paths


def test_user_list_route_is_gone():
    with TestClient(app) as client:
        assert client.get("/users").status_code == 404
