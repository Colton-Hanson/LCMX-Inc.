"""Render serves one origin, accepts postgres:// URLs, and does not start the reader in tests."""

import os
import subprocess
import sys
import textwrap
import threading
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from app.db.url import postgresql_driver_url, sqlalchemy_config_url
from app.main import app, reader_should_start
from app.same_origin import SameOriginFrontend, frontend_dist, frontend_response


def test_render_postgres_url_uses_the_psycopg_driver():
    url = "postgres://user:p%40ss@host:5432/shared_expense_dev?sslmode=require"
    assert postgresql_driver_url(url) == (
        "postgresql+psycopg://user:p%40ss@host:5432/shared_expense_dev?sslmode=require"
    )
    assert postgresql_driver_url("postgresql://user@host/shared_expense_dev") == (
        "postgresql+psycopg://user@host/shared_expense_dev"
    )
    assert postgresql_driver_url("postgresql+psycopg://user@host/shared_expense_dev") == (
        "postgresql+psycopg://user@host/shared_expense_dev"
    )
    assert postgresql_driver_url("sqlite:///./local.db") == "sqlite:///./local.db"
    assert postgresql_driver_url(None) is None
    assert sqlalchemy_config_url("postgres://user:a%b@host/shared_expense_dev") == (
        "postgresql+psycopg://user:a%%b@host/shared_expense_dev"
    )


def test_built_site_and_api_share_one_host(tmp_path):
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("HOME", encoding="utf-8")
    (dist / "assets" / "app.js").write_text("JS", encoding="utf-8")

    inner = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @inner.get("/")
    def root():
        return {"message": "api"}

    @inner.get("/balances")
    def balances(request: Request):
        return {"q": request.url.query}

    @inner.get("/health")
    def health():
        return {"status": "ok"}

    @inner.get("/docs")
    def docs():
        return {"docs": True}

    @inner.get("/openapi.json")
    def openapi():
        return {"openapi": "3.1.0"}

    @inner.get("/api/docs")
    def api_docs():
        return {"api_docs": True}

    inner.add_middleware(SameOriginFrontend, dist=dist)
    client = TestClient(inner)

    assert client.get("/api/balances?x=1").json() == {"q": "x=1"}
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/docs", headers={"Accept": "text/html"}).json() == {"docs": True}
    assert client.get("/openapi.json").json() == {"openapi": "3.1.0"}
    assert client.get("/api/docs").json() == {"api_docs": True}
    assert client.get("/assets/app.js").text == "JS"
    assert client.get("/assets/missing.js").status_code == 404
    assert "HOME" not in client.get("/assets/missing.js").text

    page = client.get("/groups/4", headers={"Accept": "text/html"})
    assert page.status_code == 200
    assert page.text == "HOME"
    assert client.get("/", headers={"Accept": "text/html"}).text == "HOME"
    # Tests and other non-browser callers still reach the API routes.
    assert client.get("/").json() == {"message": "api"}
    assert client.get("/balances").json() == {"q": ""}

    documented = FastAPI()
    documented.add_middleware(SameOriginFrontend, dist=dist)
    documented_client = TestClient(documented)
    docs_page = documented_client.get("/docs", headers={"Accept": "text/html"})
    assert docs_page.status_code == 200
    assert "HOME" not in docs_page.text
    assert "swagger" in docs_page.text.lower()
    assert documented_client.get("/openapi.json").json()["openapi"]
    assert documented_client.get("/health", headers={"Accept": "text/html"}).status_code == 404


def test_frontend_file_lookup_stays_inside_the_build(tmp_path):
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("HOME", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("nope", encoding="utf-8")
    response = frontend_response(dist, "/../secret.txt", True)
    assert response is not None
    assert response.status_code == 404


def test_root_stays_json_for_non_browser_callers():
    with TestClient(app) as client:
        response = client.get("/")
        assert response.status_code == 200
        assert response.json()["message"] == "Shared Expense Management API"
        assert client.get("/health").json()["status"] == "ok"
        assert client.get("/api/docs").status_code == 200
        html = client.get("/", headers={"Accept": "text/html"})
        if frontend_dist() is None:
            assert html.json()["message"] == "Shared Expense Management API"
        else:
            assert "text/html" in html.headers["content-type"]


def test_reader_uses_the_environment_database_url_first():
    # A stand-in dotenv keeps this from reading the real .env or the reader key.
    root = Path(__file__).resolve().parents[2]
    script = textwrap.dedent(
        """
        import os
        import sys
        import types
        from pathlib import Path

        root = Path(os.environ["LCMX_ROOT"])
        sys.path.insert(0, str(root / "receipt-reader"))
        holder = {"url": "postgresql://file-user:pw@localhost/shared_expense_dev"}
        dotenv = types.ModuleType("dotenv")
        dotenv.load_dotenv = lambda *args, **kwargs: False
        dotenv.dotenv_values = lambda path: {"DATABASE_URL": holder["url"]}
        sys.modules["dotenv"] = dotenv
        preprocess = types.ModuleType("preprocess")
        preprocess.prepare_for_reader = lambda data: data
        reader = types.ModuleType("reader")

        class ReaderError(Exception):
            pass

        reader.ReaderError = ReaderError
        reader.make_client = lambda: None
        reader.read_receipt = lambda *args, **kwargs: None
        reader.make_vlm_client = lambda: None
        reader.read_receipt_with_source = lambda *args, **kwargs: (None, "test")
        reader.to_backend = lambda found: found
        sys.modules["preprocess"] = preprocess
        sys.modules["reader"] = reader
        os.environ["DATABASE_URL"] = "postgres://env-user:pw@localhost/shared_expense_dev"
        import worker
        import sqlalchemy

        seen = {}
        original = sqlalchemy.create_engine

        def capture(url, *args, **kwargs):
            seen["url"] = url
            return original("sqlite://")

        sqlalchemy.create_engine = capture
        worker.load_backend()
        assert seen["url"] == "postgresql+psycopg://env-user:pw@localhost/shared_expense_dev"
        del os.environ["DATABASE_URL"]
        worker.load_backend()
        assert seen["url"] == "postgresql+psycopg://file-user:pw@localhost/shared_expense_dev"
        print("ok")
        """
    )
    completed = subprocess.run(
        [sys.executable, "-c", script],
        cwd=str(root / "backend"),
        env={**os.environ, "LCMX_ROOT": str(root)},
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr + completed.stdout


def test_render_stores_receipts_in_tmp_unless_a_folder_is_configured(monkeypatch, tmp_path):
    from app.receipt_storage import receipt_upload_dir

    monkeypatch.delenv("RECEIPT_UPLOAD_DIR", raising=False)
    monkeypatch.setenv("RENDER", "true")
    assert receipt_upload_dir() == Path("/tmp/lcmx-receipts")

    custom = tmp_path / "custom-receipts"
    monkeypatch.setenv("RECEIPT_UPLOAD_DIR", str(custom))
    assert receipt_upload_dir() == custom

    monkeypatch.delenv("RECEIPT_UPLOAD_DIR", raising=False)
    monkeypatch.delenv("RENDER", raising=False)
    assert receipt_upload_dir() == Path(__file__).resolve().parents[1] / "uploads" / "receipts"


def test_render_ignores_an_unwritable_upload_folder(monkeypatch, tmp_path):
    from app.receipt_storage import receipt_upload_dir

    blocker = tmp_path / "not-a-directory"
    blocker.write_bytes(b"x")
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.setenv("RECEIPT_UPLOAD_DIR", str(blocker / "receipts"))
    assert receipt_upload_dir() == Path("/tmp/lcmx-receipts")


def test_reader_start_rules(monkeypatch):
    # Off while tests run, even with a key.
    monkeypatch.setenv("PYTEST_CURRENT_TEST", "tests::render")
    monkeypatch.setenv("RECEIPT_READER_API_KEY", "not-a-real-key")
    assert reader_should_start() is False

    # On without a key: Cole's model reads first, the key only adds the Haiku fallback.
    monkeypatch.delenv("PYTEST_CURRENT_TEST")
    monkeypatch.delenv("RECEIPT_READER_API_KEY", raising=False)
    monkeypatch.delenv("RECEIPT_READER_AUTOSTART", raising=False)
    assert reader_should_start() is True

    # RECEIPT_READER_AUTOSTART=0 turns it off.
    monkeypatch.setenv("RECEIPT_READER_AUTOSTART", "0")
    assert reader_should_start() is False

    monkeypatch.setenv("RECEIPT_READER_AUTOSTART", "1")
    monkeypatch.setenv("RECEIPT_READER_API_KEY", "not-a-real-key")
    assert reader_should_start() is True
    assert not any(thread.name == "receipt-reader" for thread in threading.enumerate())
