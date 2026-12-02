
from collections import defaultdict
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.adapters.sales_history_adapter import (
    SalesHistoryAdapter
)


client = TestClient(app)


def test_forecast_api_returns_valid_response_contract():
    response = client.get("/api/v1/forecast/overview")

    assert response.status_code == 200

    data = response.json()

    assert set(data.keys()) == {
        "total_products",
        "historical_period_days",
        "forecasts"
    }

    assert data["total_products"] == 6
    assert data["historical_period_days"] == 28
    assert len(data["forecasts"]) == 6


def test_forecast_api_does_not_duplicate_marketplace_sku_pairs():
    response = client.get("/api/v1/forecast/overview")

    assert response.status_code == 200

    forecasts = response.json()["forecasts"]

    product_keys = [
        (item["marketplace"], item["sku"])
        for item in forecasts
    ]

    assert len(product_keys) == len(set(product_keys))


def test_forecast_api_matches_source_sales_history():
    response = client.get("/api/v1/forecast/overview")

    assert response.status_code == 200

    forecasts = response.json()["forecasts"]
    sales_records = SalesHistoryAdapter().get_all_sales()

    expected = defaultdict(list)

    for record in sales_records:
        key = (record.marketplace, record.sku)
        expected[key].append(record)

    assert len(forecasts) == len(expected)

    for forecast in forecasts:
        key = (
            forecast["marketplace"],
            forecast["sku"]
        )

        source_records = expected[key]

        expected_total = sum(
            record.quantity_sold
            for record in source_records
        )

        expected_days = len({
            record.date
            for record in source_records
        })

        expected_average = (
          Decimal(expected_total) / Decimal(expected_days)
)

        actual_average = Decimal(
    forecast["average_daily_demand"]
)

    assert forecast["total_units_sold"] == expected_total
    assert forecast["historical_days"] == expected_days

    assert actual_average == expected_average 


def test_forecast_api_returns_consistent_results_on_repeated_requests():
    first_response = client.get("/api/v1/forecast/overview")
    second_response = client.get("/api/v1/forecast/overview")

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert first_response.json() == second_response.json()
