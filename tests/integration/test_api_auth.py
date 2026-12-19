from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from backend.core.settings import settings
from backend.main import app

client = TestClient(app)


@pytest.mark.parametrize("method,path", [
    ("GET", "/api/v1/history"),
    ("DELETE", "/api/v1/history/1"),
    ("POST", "/api/v1/review"),
    ("POST", "/api/v1/review/start?pull_number=1"),
    ("GET", "/api/v1/review/jobs"),
    ("GET", "/api/v1/github/pulls"),
    ("POST", "/api/v1/github/pulls/1/review"),
    ("GET", "/api/v1/dashboard"),
    ("GET", "/api/v1/metrics"),
])
def test_sensitive_endpoints_require_auth(method, path):
    response = client.request(method, path, json={"code": "print(1)", "language": "Python"})
    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_wrong_token_rejected_even_in_debug(monkeypatch):
    monkeypatch.setattr(settings, "DEBUG", True)
    response = client.get("/api/v1/history", headers={"Authorization": "Bearer incorrect"})
    assert response.status_code == 401


def test_missing_configuration_fails_closed(monkeypatch):
    monkeypatch.setattr(settings, "REVIEW_API_TOKEN", "")
    assert client.get("/api/v1/history").status_code == 503
    assert client.get("/api/v1/health").status_code == 200


def test_authenticated_request_reaches_handler():
    with patch("backend.api.routes.history.history_service.get_all_reviews", return_value=[]) as handler:
        response = client.get("/api/v1/history", headers={"Authorization": "Bearer synthetic-test-token"})
    assert response.status_code == 200
    handler.assert_called_once()
