
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_get_all_inventory():
    response = client.get("/api/v1/inventory")

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["total"] == 6
    assert len(data["inventory"]) == 6


def test_inventory_response_structure():
    response = client.get("/api/v1/inventory")

    item = response.json()["inventory"][0]

    expected_fields = {
        "marketplace",
        "sku",
        "warehouse_id",
        "quantity",
        "reserved_quantity",
        "safety_stock",
        "updated_at",
        "available_stock"
    }

    assert expected_fields.issubset(item.keys())


def test_available_stock_is_calculated():
    response = client.get("/api/v1/inventory")

    ozon_item = next(
        item for item in response.json()["inventory"]
        if item["marketplace"] == "OZON"
        and item["sku"] == "SKU-105"
    )

    assert ozon_item["available_stock"] == 75


def test_filter_inventory_by_marketplace():
    response = client.get(
        "/api/v1/inventory",
        params={"marketplace": "OZON"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 3
    assert all(
        item["marketplace"] == "OZON"
        for item in data["inventory"]
    )


def test_filter_inventory_by_warehouse():
    response = client.get(
        "/api/v1/inventory",
        params={"warehouse_id": "MOSCOW-01"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2
    assert all(
        item["warehouse_id"] == "MOSCOW-01"
        for item in data["inventory"]
    )


def test_filter_by_marketplace_and_warehouse():
    response = client.get(
        "/api/v1/inventory",
        params={
            "marketplace": "OZON",
            "warehouse_id": "MOSCOW-01"
        }
    )

    assert response.status_code == 200
    assert response.json()["total"] == 2


def test_get_inventory_by_sku():
    response = client.get(
        "/api/v1/inventory/SKU-105"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["sku"] == "SKU-105"
    assert data["total"] == 2


def test_get_inventory_by_sku_and_marketplace():
    response = client.get(
        "/api/v1/inventory/SKU-105",
        params={"marketplace": "WB"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["inventory"][0]["marketplace"] == "WB"


def test_unknown_sku_returns_empty_list():
    response = client.get(
        "/api/v1/inventory/UNKNOWN-SKU"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 0
    assert data["inventory"] == []


def test_invalid_marketplace_returns_422():
    response = client.get(
        "/api/v1/inventory",
        params={"marketplace": "AMAZON"}
    )

    assert response.status_code == 422


def test_post_inventory_is_not_allowed():
    response = client.post("/api/v1/inventory")

    assert response.status_code == 405
