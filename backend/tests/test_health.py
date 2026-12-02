
from datetime import datetime

from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_health_check_returns_200():
    response = client.get("/api/v1/health")

    assert response.status_code == 200


def test_health_check_returns_correct_json():
    response = client.get("/api/v1/health")

    data = response.json()

    assert data["success"] is True
    assert data["service"] == "AI Logistics Agent"
    assert data["status"] == "healthy"


def test_health_check_contains_valid_timestamp():
    response = client.get("/api/v1/health")

    timestamp = response.json()["timestamp"]

    parsed_timestamp = datetime.fromisoformat(timestamp)

    assert parsed_timestamp.tzinfo is not None
    assert parsed_timestamp.utcoffset() is not None


def test_unknown_endpoint_returns_404():
    response = client.get("/api/v1/heath")

    assert response.status_code == 404


def test_health_check_rejects_post_method():
    response = client.post("/api/v1/health")

    assert response.status_code == 405


def test_root_endpoint_returns_200():
    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "AI Logistics Agent is running"
