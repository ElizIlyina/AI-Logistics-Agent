
import pytest

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import orders as orders_api
from backend.app.services.order_service import OrderService
from backend.app.services.order_lifecycle_service import OrderLifecycleService
from backend.app.services.order_state_repository import OrderStateRepository


@pytest.fixture
def client(tmp_path, monkeypatch):
    repository = OrderStateRepository(
        file_path=tmp_path / "order_state.json"
    )

    service = OrderService(state_repository=repository)

    lifecycle_service = OrderLifecycleService(
        order_service=service,
        repository=repository,
    )

    monkeypatch.setattr(orders_api, "order_service", service)
    monkeypatch.setattr(
        orders_api,
        "order_lifecycle_service",
        lifecycle_service,
    )

    return TestClient(app)


def test_get_order_success(client):
    response = client.get(
        "/api/v1/orders/OZ-1001?marketplace=OZON"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["order"]["order_id"] == "OZ-1001"
    assert data["order"]["status"] == "NEW"


def test_get_unknown_order_returns_404(client):
    response = client.get(
        "/api/v1/orders/UNKNOWN-999?marketplace=OZON"
    )

    assert response.status_code == 404


def test_get_order_without_marketplace(client):
    response = client.get("/api/v1/orders/OZ-1001")

    assert response.status_code == 200
    assert response.json()["order"]["marketplace"] == "OZON"


def test_update_order_status_success(client):
    response = client.patch(
        "/api/v1/orders/OZ-1001/status?marketplace=OZON",
        json={"new_status": "AWAITING_PACKAGING"},
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["order"]["status"] == "AWAITING_PACKAGING"


def test_reject_invalid_status_transition(client):
    response = client.patch(
        "/api/v1/orders/OZ-1001/status?marketplace=OZON",
        json={"new_status": "IN_DELIVERY"},
    )

    assert response.status_code == 409


def test_reject_invalid_status_value(client):
    response = client.patch(
        "/api/v1/orders/OZ-1001/status?marketplace=OZON",
        json={"new_status": "UNKNOWN_STATUS"},
    )

    assert response.status_code == 422


def test_reject_status_update_with_extra_field(client):
    response = client.patch(
        "/api/v1/orders/OZ-1001/status?marketplace=OZON",
        json={
            "new_status": "AWAITING_PACKAGING",
            "unexpected": "value",
        },
    )

    assert response.status_code == 422


def test_cancel_order_success(client):
    response = client.post(
        "/api/v1/orders/OZ-1001/cancel?marketplace=OZON",
        json={"reason": "Customer requested cancellation"},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["order"]["status"] == "CANCELLED"
    assert data["order"]["incident"] == "Customer requested cancellation"


def test_cancel_order_without_reason(client):
    response = client.post(
        "/api/v1/orders/OZ-1001/cancel?marketplace=OZON",
        json={},
    )

    assert response.status_code == 422


def test_cancel_order_with_short_reason(client):
    response = client.post(
        "/api/v1/orders/OZ-1001/cancel?marketplace=OZON",
        json={"reason": "ab"},
    )

    assert response.status_code == 422


def test_repeated_cancellation_is_idempotent(client):
    url = "/api/v1/orders/OZ-1001/cancel?marketplace=OZON"
    payload = {"reason": "Customer requested cancellation"}

    first_response = client.post(url, json=payload)
    second_response = client.post(url, json=payload)

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    history_response = client.get(
        "/api/v1/orders/OZ-1001/history?marketplace=OZON"
    )

    assert history_response.status_code == 200
    assert history_response.json()["total"] == 1


def test_repeated_cancellation_with_different_reason(client):
    url = "/api/v1/orders/OZ-1001/cancel?marketplace=OZON"

    client.post(
        url,
        json={"reason": "Customer requested cancellation"},
    )

    response = client.post(
        url,
        json={"reason": "Different cancellation reason"},
    )

    assert response.status_code == 409


def test_get_order_history(client):
    client.patch(
        "/api/v1/orders/OZ-1001/status?marketplace=OZON",
        json={"new_status": "AWAITING_PACKAGING"},
    )

    response = client.get(
        "/api/v1/orders/OZ-1001/history?marketplace=OZON"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["total"] == 1
    assert data["history"][0]["previous_status"] == "NEW"
    assert data["history"][0]["new_status"] == "AWAITING_PACKAGING"


def test_get_history_for_unknown_order(client):
    response = client.get(
        "/api/v1/orders/UNKNOWN-999/history?marketplace=OZON"
    )

    assert response.status_code == 404


def test_orders_list_backward_compatibility(client):
    response = client.get("/api/v1/orders")

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["total"] == 10
    assert len(data["orders"]) == 10
