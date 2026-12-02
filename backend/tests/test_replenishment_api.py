
from decimal import Decimal, ROUND_CEILING

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.services.inventory_service import InventoryService
from backend.app.services.forecast_service import ForecastService


client = TestClient(app)


def test_replenishment_api_returns_valid_response_contract():
    response = client.get("/api/v1/replenishment/overview")

    assert response.status_code == 200

    data = response.json()

    assert set(data.keys()) == {
        "total_products",
        "products_to_replenish",
        "total_replenishment_quantity",
        "recommendations",
    }


def test_replenishment_api_returns_all_six_products():
    response = client.get("/api/v1/replenishment/overview")

    assert response.status_code == 200

    data = response.json()

    assert data["total_products"] == 6
    assert len(data["recommendations"]) == 6


def test_replenishment_api_has_no_duplicate_marketplace_sku_pairs():
    response = client.get("/api/v1/replenishment/overview")

    assert response.status_code == 200

    recommendations = response.json()["recommendations"]

    keys = [
        (item["marketplace"], item["sku"])
        for item in recommendations
    ]

    assert len(keys) == len(set(keys))


def test_replenishment_api_matches_inventory_and_forecast_sources():
    response = client.get("/api/v1/replenishment/overview")

    assert response.status_code == 200

    recommendations = response.json()["recommendations"]

    inventory_records = InventoryService().get_all_inventory()
    forecast_overview = ForecastService().generate_forecast()

    inventory_map = {
        (item.marketplace, item.sku): item
        for item in inventory_records
    }

    forecast_map = {
        (item.marketplace, item.sku): item
        for item in forecast_overview.forecasts
    }

    assert len(recommendations) == len(inventory_map)
    assert set(inventory_map) == set(forecast_map)

    for recommendation in recommendations:
        key = (
            recommendation["marketplace"],
            recommendation["sku"],
        )

        inventory = inventory_map[key]
        forecast = forecast_map[key]

        available_stock = inventory.available_stock

        target_stock = (
            forecast.average_daily_demand * Decimal("12")
            + Decimal(inventory.safety_stock)
        )

        expected_quantity = max(
            0,
            int(
                (target_stock - Decimal(available_stock))
                .to_integral_value(rounding=ROUND_CEILING)
            ),
        )

        assert recommendation["available_stock"] == available_stock
        assert recommendation["safety_stock"] == inventory.safety_stock
        assert Decimal(
            recommendation["average_daily_demand"]
        ) == forecast.average_daily_demand
        assert Decimal(
            recommendation["target_stock"]
        ) == target_stock
        assert recommendation["lead_time_days"] == 5
        assert recommendation["review_period_days"] == 7
        assert recommendation["replenishment_quantity"] == expected_quantity


def test_replenishment_api_summary_totals_are_consistent():
    response = client.get("/api/v1/replenishment/overview")

    assert response.status_code == 200

    data = response.json()
    recommendations = data["recommendations"]

    expected_products_to_replenish = sum(
        1
        for item in recommendations
        if item["replenishment_quantity"] > 0
    )

    expected_total_quantity = sum(
        item["replenishment_quantity"]
        for item in recommendations
    )

    assert data["products_to_replenish"] == expected_products_to_replenish
    assert data["total_replenishment_quantity"] == expected_total_quantity


def test_replenishment_api_returns_consistent_results():
    first_response = client.get("/api/v1/replenishment/overview")
    second_response = client.get("/api/v1/replenishment/overview")

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert first_response.json() == second_response.json()
