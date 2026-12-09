import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app  # noqa: E402


@pytest.fixture
def client():
    app.config["TESTING"] = False  # let the 500 handler run instead of re-raising
    app.config["PROPAGATE_EXCEPTIONS"] = False
    return app.test_client()


def test_home(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Datadog-monitored Flask App" in res.data


def test_compute_returns_result_and_duration(client):
    res = client.get("/compute")
    assert res.status_code == 200
    assert f"Computation result: {sum(i * 2 for i in range(100000))}".encode() in res.data
    assert b"Duration:" in res.data


def test_api_data_accepts_json(client):
    res = client.post("/api/data", json={"cpu": 42})
    assert res.status_code == 200
    body = res.get_json()
    assert body["status"] == "success"
    assert "timestamp" in body


def test_error_endpoint_returns_json_500(client):
    res = client.get("/error")
    assert res.status_code == 500
    assert res.get_json() == {"error": "Internal server error"}


def test_unknown_route_returns_json_404(client):
    res = client.get("/does-not-exist")
    assert res.status_code == 404
    assert res.get_json() == {"error": "Endpoint not found"}
