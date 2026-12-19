import pytest

from backend.core.settings import settings


@pytest.fixture(autouse=True)
def synthetic_api_token(monkeypatch):
    monkeypatch.setattr(settings, "REVIEW_API_TOKEN", "synthetic-test-token")
