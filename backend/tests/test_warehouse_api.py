
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)

ENDPOINT = "/api/v1/warehouses/overview"


def test_warehouse_overview_returns_success_and_valid_contract():
    response = client.get(ENDPOINT)

    assert response.status_code == 200

    data = response.json()

    assert set(data.keys()) == {
        "total_warehouses",
        "total_products",
        "physical_stock",
        "reserved_stock",
        "available_stock",
        "low_stock_products",
        "warehouses",
    }

    assert isinstance(data["warehouses"], list)


def test_warehouse_overview_returns_expected_aggregates():
    response = client.get(ENDPOINT)

    assert response.status_code == 200

    data = response.json()

    assert data["total_warehouses"] == 4
    assert data["total_products"] == 6
    assert data["physical_stock"] == 597
    assert data["reserved_stock"] == 128
    assert data["available_stock"] == 469
    assert data["low_stock_products"] == 1


def test_warehouse_overview_separates_marketplaces():
    response = client.get(ENDPOINT)

    assert response.status_code == 200

    warehouses = response.json()["warehouses"]

    warehouse_keys = [
        (item["marketplace"], item["warehouse_id"])
        for item in warehouses
    ]

    assert len(warehouse_keys) == 4
    assert len(set(warehouse_keys)) == 4

    assert set(warehouse_keys) == {
        ("OZON", "MOSCOW-01"),
        ("OZON", "SAINT-PETERSBURG-01"),
        ("WB", "KOLOEDINO-01"),
        ("WB", "KAZAN-01"),
    }


def test_warehouse_overview_calculates_low_stock_correctly():
    response = client.get(ENDPOINT)

    assert response.status_code == 200

    data = response.json()

    assert data["low_stock_products"] == 1

    low_stock_records = []

    for warehouse in data["warehouses"]:
        assert (
            warehouse["low_stock_products"]
            + warehouse["normal_stock_products"]
            == warehouse["total_products"]
        )

        if warehouse["low_stock_products"] > 0:
            low_stock_records.append(warehouse)

    assert len(low_stock_records) == 1

    low_stock_warehouse = low_stock_records[0]

    assert low_stock_warehouse["marketplace"] == "WB"
    assert low_stock_warehouse["warehouse_id"] == "KOLOEDINO-01"
    assert low_stock_warehouse["low_stock_products"] == 1


def test_warehouse_overview_contains_correct_warehouse_aggregates():
    response = client.get(ENDPOINT)

    assert response.status_code == 200

    warehouses = response.json()["warehouses"]

    warehouse_map = {
        (item["marketplace"], item["warehouse_id"]): item
        for item in warehouses
    }

    moscow = warehouse_map[("OZON", "MOSCOW-01")]

    assert moscow["total_products"] == 2
    assert moscow["physical_stock"] == 112
    assert moscow["reserved_stock"] == 27
    assert moscow["available_stock"] == 85
    assert moscow["low_stock_products"] == 0

    kolodedino = warehouse_map[("WB", "KOLOEDINO-01")]

    assert kolodedino["total_products"] == 2
    assert kolodedino["physical_stock"] == 85
    assert kolodedino["reserved_stock"] == 21
    assert kolodedino["available_stock"] == 64
    assert kolodedino["low_stock_products"] == 1


def test_warehouse_overview_is_consistent_between_repeated_requests():
    first_response = client.get(ENDPOINT)
    second_response = client.get(ENDPOINT)

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert first_response.json() == second_response.json()
