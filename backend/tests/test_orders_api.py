
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_get_orders_returns_200():
    response = client.get("/api/v1/orders")

    assert response.status_code == 200


def test_get_orders_returns_correct_structure():
    response = client.get("/api/v1/orders")
    data = response.json()

    assert data["success"] is True
    assert data["total"] == 10
    assert isinstance(data["orders"], list)


def test_get_orders_contains_both_marketplaces():
    response = client.get("/api/v1/orders")
    orders = response.json()["orders"]

    marketplaces = {
        order["marketplace"] for order in orders
    }

    assert marketplaces == {"OZON", "WB"}


def test_get_orders_contains_unique_ids():
    response = client.get("/api/v1/orders")
    orders = response.json()["orders"]

    order_ids = [
        order["order_id"] for order in orders
    ]

    assert len(order_ids) == len(set(order_ids))


def test_post_orders_returns_405():
    response = client.post("/api/v1/orders")

    assert response.status_code == 405


def test_unknown_orders_endpoint_returns_404():
    response = client.get("/api/v1/order")

    assert response.status_code == 404
