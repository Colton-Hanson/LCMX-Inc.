"""Verify the old public user-directory endpoint is removed."""

from fastapi.testclient import TestClient

from app.main import app


def test_users_endpoint_is_removed():
    with TestClient(app) as client:
        response = client.get("/users")
        assert response.status_code == 404


def test_users_endpoint_is_not_in_openapi():
    with TestClient(app) as client:
        response = client.get("/openapi.json")
        assert response.status_code == 200
        assert "/users" not in response.json()["paths"]
