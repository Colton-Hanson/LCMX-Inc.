"""Edit rule (Dec 6): a group admin, or the person who added the expense, scanned ones included."""
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.api.routes.expenses import _expense_metadata
from app.main import app
from models import UserGroup
from test_receipt_confirmation import scenario, send  # noqa: F401  (scenario is a pytest fixture)


def row(created_by):
    return SimpleNamespace(id=7, created_by=created_by)


def test_creator_can_edit_typed_expense_but_not_delete():
    meta = _expense_metadata(row(5), {}, False, 5)
    assert meta["can_edit"] is True and meta["can_delete"] is False


def test_other_member_cannot_edit():
    meta = _expense_metadata(row(5), {}, False, 6)
    assert meta["can_edit"] is False and meta["can_delete"] is False


def test_creator_can_edit_receipt_linked_expense_but_not_delete():
    meta = _expense_metadata(row(5), {7: 3}, False, 5)
    assert meta["can_edit"] is True and meta["can_delete"] is False


def test_other_member_cannot_edit_receipt_linked_expense():
    meta = _expense_metadata(row(5), {7: 3}, False, 6)
    assert meta["can_edit"] is False


def test_admin_can_do_both():
    meta = _expense_metadata(row(5), {7: 3}, True, 6)
    assert meta["can_edit"] is True and meta["can_delete"] is True


# ---- the confirmed-receipt endpoints (GET and PUT /receipts/{id}/confirmed) --------------------------------------

def _scanned_by_alice(s):
    """Alice (not an admin) scans and confirms a receipt, so she is the creator of the expense."""
    response = send(s)
    assert response.status_code == 201, response.text
    return TestClient(app), f"/receipts/{s['receipt'].id}/confirmed"


def test_creator_who_is_not_admin_can_open_and_save_a_confirmed_receipt(scenario):
    s = scenario
    client, path = _scanned_by_alice(s)
    assert s["db"].get(UserGroup, (s["alice"].id, s["group"].id)).is_admin is False
    opened = client.get(path)
    assert opened.status_code == 200, opened.text
    payload = opened.json()
    payload["description"] = "Fixed by the person who made it"
    saved = client.put(path, json=payload)
    assert saved.status_code == 200, saved.text


def test_member_who_is_neither_creator_nor_admin_gets_403(scenario):
    s = scenario
    client, path = _scanned_by_alice(s)
    payload = client.get(path).json()
    app.dependency_overrides[get_current_user] = lambda: s["bob"]
    assert client.get(path).status_code == 403
    assert client.put(path, json=payload).status_code == 403


def test_group_admin_who_is_not_the_creator_still_can(scenario):
    s = scenario
    client, path = _scanned_by_alice(s)
    payload = client.get(path).json()
    s["db"].get(UserGroup, (s["bob"].id, s["group"].id)).is_admin = True
    s["db"].commit()
    app.dependency_overrides[get_current_user] = lambda: s["bob"]
    assert client.get(path).status_code == 200
    assert client.put(path, json=payload).status_code == 200


def test_delete_of_a_scanned_expense_stays_admin_only(scenario):
    s = scenario
    client, path = _scanned_by_alice(s)
    expense_id = client.get(path).json()["expense_id"]
    assert client.delete(f"/expenses/{expense_id}").status_code == 403  # Alice made it but is not an admin
