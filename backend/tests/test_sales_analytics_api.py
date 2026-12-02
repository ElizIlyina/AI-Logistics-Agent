
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_sales_analytics_overview_returns_200():
    response = client.get("/api/v1/analytics/overview")

    assert response.status_code == 200


def test_sales_analytics_returns_correct_total_orders():
    response = client.get("/api/v1/analytics/overview")

    data = response.json()

    assert data["success"] is True
    assert data["marketplace"] == "ALL"
    assert data["analytics"]["total_orders"] == 10


def test_sales_analytics_returns_correct_marketplace_counts():
    response = client.get("/api/v1/analytics/overview")

    analytics = response.json()["analytics"]

    assert analytics["orders_by_marketplace"]["OZON"] == 5
    assert analytics["orders_by_marketplace"]["WB"] == 5


def test_sales_analytics_ozon_filter():
    response = client.get(
        "/api/v1/analytics/overview?marketplace=OZON"
    )

    data = response.json()

    assert response.status_code == 200
    assert data["marketplace"] == "OZON"
    assert data["analytics"]["total_orders"] == 5


def test_sales_analytics_wb_filter():
    response = client.get(
        "/api/v1/analytics/overview?marketplace=WB"
    )

    data = response.json()

    assert response.status_code == 200
    assert data["marketplace"] == "WB"
    assert data["analytics"]["total_orders"] == 5


def test_sales_analytics_status_counts_match_total():
    response = client.get("/api/v1/analytics/overview")

    analytics = response.json()["analytics"]

    assert sum(
        analytics["orders_by_status"].values()
    ) == analytics["total_orders"]


def test_sales_analytics_fulfillment_counts_match_total():
    response = client.get("/api/v1/analytics/overview")

    analytics = response.json()["analytics"]

    assert sum(
        analytics["orders_by_fulfillment"].values()
    ) == analytics["total_orders"]


def test_sales_analytics_invalid_marketplace_returns_422():
    response = client.get(
        "/api/v1/analytics/overview?marketplace=AMAZON"
    )

    assert response.status_code == 422


def test_sales_analytics_date_range_returns_all_orders():
    response = client.get(
        "/api/v1/analytics/overview",
        params={
            "date_from": "2000-01-01",
            "date_to": "2100-12-31"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["analytics"]["total_orders"] == 10


def test_sales_analytics_empty_date_range():
    response = client.get(
        "/api/v1/analytics/overview",
        params={
            "date_from": "2000-01-01",
            "date_to": "2000-01-02"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["analytics"]["total_orders"] == 0
    assert data["analytics"]["orders_by_status"] == {}


def test_sales_analytics_daily_counts_match_total():
    response = client.get(
        "/api/v1/analytics/overview",
        params={
            "date_from": "2000-01-01",
            "date_to": "2100-12-31"
        }
    )

    analytics = response.json()["analytics"]

    assert sum(
        analytics["orders_by_date"].values()
    ) == analytics["total_orders"]


def test_sales_analytics_invalid_date_range_returns_422():
    response = client.get(
        "/api/v1/analytics/overview",
        params={
            "date_from": "2026-11-11",
            "date_to": "2026-11-01"
        }
    )

    assert response.status_code == 422


def test_sales_analytics_invalid_date_format_returns_422():
    response = client.get(
        "/api/v1/analytics/overview",
        params={
            "date_from": "invalid"
        }
    )

    assert response.status_code == 422


def test_sales_analytics_marketplace_and_date_filters():
    response = client.get(
        "/api/v1/analytics/overview",
        params={
            "marketplace": "OZON",
            "date_from": "2000-01-01",
            "date_to": "2100-12-31"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["analytics"]["total_orders"] == 5
    assert data["analytics"]["orders_by_marketplace"]["OZON"] == 5
    assert data["analytics"]["orders_by_marketplace"]["WB"] == 0
