"""A receipt typed in by hand (Dec 6): POST /receipts/manual, then items and confirm like a scanned one."""
from fastapi.testclient import TestClient

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.main import app
from models import Receipt
from test_receipt_confirmation import scenario  # noqa: F401  (a pytest fixture)


def client_for(s, actor="alice"):
    app.dependency_overrides[get_current_user] = lambda: s[actor]
    app.dependency_overrides[get_db] = lambda: s["db"]
    return TestClient(app)


def test_manual_receipt_is_read_has_no_picture_and_goes_through_items_and_confirm(scenario):
    s = scenario
    client = client_for(s)
    made = client.post("/receipts/manual", json={"group_id": s["group"].id, "store": " Corner Cafe "})
    assert made.status_code == 201, made.text
    body = made.json()
    assert body["status"] == "read" and body["file_type"] == "img" and body["size"] == 0
    row = s["db"].get(Receipt, body["id"])
    assert row.file_path is None and row.store == "Corner Cafe" and row.receipt_date is not None

    shown = client.get(f"/receipts/{body['id']}")
    assert shown.status_code == 200 and shown.json()["file_type"] == "img" and shown.json()["items"] == []
    assert client.get(f"/receipts/{body['id']}/picture").status_code in (404, 409)  # there is no picture

    items = client.put(f"/receipts/{body['id']}/items", json={
        "items": [{"name": "Latte", "quantity": 2, "unit_price": "4.50"}, {"name": "Muffin", "quantity": 1, "unit_price": "3.00"}],
        "tax": "0.96", "tip": "1.00"})
    assert items.status_code == 200, items.text
    saved = items.json()["items"]
    alice, bob = s["alice"].id, s["bob"].id
    confirmed = client.post(f"/receipts/{body['id']}/confirm", json={
        "paid_by": alice, "description": "Corner Cafe", "category": "food", "tax": "0.96", "tip": "1.00",
        "assignments": [{"item_id": it["id"], "member_ids": [alice, bob]} for it in saved]})
    assert confirmed.status_code == 201, confirmed.text
    assert confirmed.json()["amount"] == "13.96"  # items 12.00 + tax 0.96 + tip 1.00


def test_manual_receipt_needs_group_membership(scenario):
    s = scenario
    client = client_for(s, "outsider")
    assert client.post("/receipts/manual", json={"group_id": s["group"].id}).status_code == 403
    assert client.post("/receipts/manual", json={"group_id": 0}).status_code == 422
