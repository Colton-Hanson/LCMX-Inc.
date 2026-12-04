import pytest
import sys


@pytest.fixture(autouse=True)
def reset_rate_limiter():
    # TestClient instances share a synthetic IP. Isolate unrelated tests, while
    # keeping the production middleware enabled within each test.
    module = sys.modules.get('app.main')
    if module is not None:
        module.app.state.rate_limiter.clear()
    yield
    module = sys.modules.get('app.main')
    if module is not None:
        module.app.state.rate_limiter.clear()
