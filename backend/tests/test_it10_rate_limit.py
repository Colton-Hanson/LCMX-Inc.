import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.rate_limit import LIMITS, RateLimiter, install_rate_limit


@pytest.mark.parametrize('path', list(LIMITS))
def test_limited_routes(path):
    app = FastAPI()
    app.post(path)(lambda: {'ok': True})
    install_rate_limit(app)
    with TestClient(app) as client:
        for _ in range(LIMITS[path]):
            assert client.post(path).status_code == 200
        response = client.post(path)
        assert response.status_code == 429
        assert int(response.headers['Retry-After']) > 0


def test_reset_and_independent_keys():
    now = [0]
    limiter = RateLimiter(clock=lambda: now[0])
    assert limiter.check(('a', '/auth/login'), 1) is None
    assert limiter.check(('a', '/auth/login'), 1) == 60
    assert limiter.check(('b', '/auth/login'), 1) is None
    assert limiter.check(('a', '/receipts'), 1) is None
    now[0] = 60
    assert limiter.check(('a', '/auth/login'), 1) is None


def test_api_docs():
    from app.main import app
    with TestClient(app) as client:
        assert client.get('/api/docs').status_code == 200
        assert client.get('/docs').status_code == 200
        assert client.get('/openapi.json').status_code == 200
