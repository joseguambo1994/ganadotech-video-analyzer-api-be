import pytest
from fastapi.testclient import TestClient

from src.infrastructure.dependencies import get_detect_sheep_use_case
from src.main import app


@pytest.fixture
def client() -> TestClient:
    app.dependency_overrides.clear()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def override_detection_use_case():
    def _override(stub_use_case):
        app.dependency_overrides[get_detect_sheep_use_case] = lambda: stub_use_case

    return _override
