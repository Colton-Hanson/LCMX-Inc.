"""Regression tests: /users must not disclose the global email directory."""

from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.main import app


def test_users_requires_login():
    with TestClient(app) as client:
        response = client.get("/users")
    assert response.status_code == 401


def test_users_only_returns_current_account():
    fake_user = SimpleNamespace(id=73, email="current@example.test")
    app.dependency_overrides[get_current_user] = lambda: fake_user
    try:
        with TestClient(app) as client:
            response = client.get("/users")
    finally:
        app.dependency_overrides.pop(get_current_user, None)

    assert response.status_code == 200
    assert response.json() == [{"id": 73, "email": "current@example.test"}]
