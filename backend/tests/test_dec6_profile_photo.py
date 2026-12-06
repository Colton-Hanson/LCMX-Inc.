"""Profile photo upload (Dec 6): POST, GET and DELETE /profile/photo."""
from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.api.dependencies import get_current_user
from app.api.routes import profile as profile_routes
from app.db.session import get_db
from app.main import app
from test_receipt_confirmation import scenario  # noqa: F401  (a pytest fixture: rolled-back database with users)


def picture(fmt="PNG", size=(300, 200), color=(200, 40, 40)):
    out = BytesIO()
    Image.new("RGB", size, color).save(out, format=fmt)
    return out.getvalue()


def client_for(s, tmp_path, monkeypatch):
    monkeypatch.setattr(profile_routes, "PROFILE_PHOTO_DIR", tmp_path / "photos")  # the fixture keeps its own file in tmp_path
    app.dependency_overrides[get_current_user] = lambda: s["alice"]
    app.dependency_overrides[get_db] = lambda: s["db"]
    return TestClient(app)


def test_upload_makes_a_small_square_jpeg_and_sets_the_path(scenario, tmp_path, monkeypatch):
    s = scenario
    client = client_for(s, tmp_path, monkeypatch)
    sent = client.post("/profile/photo", files={"file": ("me.png", picture(), "image/png")})
    assert sent.status_code == 200, sent.text
    assert sent.json()["photo_url"] == f"uploads/profile_photos/{s['alice'].id}.jpg"
    got = client.get("/profile/photo")
    assert got.status_code == 200 and got.headers["content-type"] == "image/jpeg"
    with Image.open(BytesIO(got.content)) as image:
        assert image.format == "JPEG" and image.size == (256, 256)


def test_get_is_404_until_a_photo_is_uploaded_and_after_it_is_removed(scenario, tmp_path, monkeypatch):
    s = scenario
    client = client_for(s, tmp_path, monkeypatch)
    assert client.get("/profile/photo").status_code == 404
    client.post("/profile/photo", files={"file": ("me.jpg", picture("JPEG"), "image/jpeg")})
    removed = client.delete("/profile/photo")
    assert removed.status_code == 200 and removed.json()["photo_url"] is None
    assert client.get("/profile/photo").status_code == 404


def test_rejects_files_that_are_not_pictures_and_oversized_files(scenario, tmp_path, monkeypatch):
    s = scenario
    client = client_for(s, tmp_path, monkeypatch)
    assert client.post("/profile/photo", files={"file": ("x.png", b"not a picture", "image/png")}).status_code == 422
    assert client.post("/profile/photo", files={"file": ("x.png", b"", "image/png")}).status_code == 422
    monkeypatch.setattr(profile_routes, "MAX_PHOTO_BYTES", 100)
    assert client.post("/profile/photo", files={"file": ("big.png", picture(), "image/png")}).status_code == 413
    assert not (tmp_path / "photos").exists() or not list((tmp_path / "photos").iterdir())  # nothing was saved


def test_a_picture_is_private_to_its_owner(scenario, tmp_path, monkeypatch):
    s = scenario
    client = client_for(s, tmp_path, monkeypatch)
    client.post("/profile/photo", files={"file": ("me.png", picture(), "image/png")})
    app.dependency_overrides[get_current_user] = lambda: s["bob"]
    assert client.get("/profile/photo").status_code == 404  # Bob has none; he cannot read Alice's
