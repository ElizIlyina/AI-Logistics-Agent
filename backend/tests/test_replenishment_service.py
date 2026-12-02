
from decimal import Decimal

import pytest

from backend.app.services.replenishment_service import ReplenishmentService
from backend.app.schemas.inventory import Inventory
from backend.app.schemas.forecast import ForecastItem, ForecastOverview


class FakeInventoryService:
    def __init__(self, records):
        self.records = records

    def get_all_inventory(self):
        return self.records


class FakeForecastService:
    def __init__(self, overview):
        self.overview = overview

    def generate_forecast(self):
        return self.overview


def make_inventory(
    marketplace="OZON",
    sku="SKU-105",
    quantity=100,
    reserved=20,
    safety_stock=15,
):
    return Inventory(
        marketplace=marketplace,
        sku=sku,
        warehouse_id="TEST-WH",
        quantity=quantity,
        reserved_quantity=reserved,
        safety_stock=safety_stock,
        updated_at="2026-11-12T09:00:00+03:00",
    )


def make_forecast(
    marketplace="OZON",
    sku="SKU-105",
    average_daily_demand="5",
):
    return ForecastItem(
        marketplace=marketplace,
        sku=sku,
        historical_days=28,
        total_units_sold=140,
        average_daily_demand=Decimal(average_daily_demand),
        forecast_7_days=Decimal("35"),
        forecast_14_days=Decimal("70"),
        forecast_30_days=Decimal("150"),
    )


def make_service(inventory_records, forecast_items):
    forecast_overview = ForecastOverview(
        total_products=len(forecast_items),
        historical_period_days=28,
        forecasts=forecast_items,
    )

    return ReplenishmentService(
        inventory_service=FakeInventoryService(inventory_records),
        forecast_service=FakeForecastService(forecast_overview),
    )


def test_replenishment_calculates_correct_quantity():
    service = make_service(
        [make_inventory(quantity=40, reserved=10, safety_stock=15)],
        [make_forecast(average_daily_demand="5")],
    )

    result = service.generate_recommendations()
    item = result.recommendations[0]

    # Available = 40 - 10 = 30
    # Target = 5 * (5 + 7) + 15 = 75
    # Replenishment = 75 - 30 = 45
    assert item.available_stock == 30
    assert item.target_stock == Decimal("75")
    assert item.replenishment_quantity == 45


def test_same_sku_on_different_marketplaces_is_separated():
    service = make_service(
        [
            make_inventory("OZON", "SKU-105", 100, 20, 15),
            make_inventory("WB", "SKU-105", 30, 5, 10),
        ],
        [
            make_forecast("OZON", "SKU-105", "5"),
            make_forecast("WB", "SKU-105", "10"),
        ],
    )

    result = service.generate_recommendations()

    assert result.total_products == 2
    assert len(result.recommendations) == 2

    ozon = next(
        item for item in result.recommendations
        if item.marketplace == "OZON"
    )
    wb = next(
        item for item in result.recommendations
        if item.marketplace == "WB"
    )

    assert ozon.replenishment_quantity == 0
    assert wb.replenishment_quantity == 105


def test_no_replenishment_when_stock_exceeds_target():
    service = make_service(
        [make_inventory(quantity=200, reserved=0, safety_stock=15)],
        [make_forecast(average_daily_demand="5")],
    )

    result = service.generate_recommendations()

    assert result.recommendations[0].replenishment_quantity == 0
    assert result.products_to_replenish == 0
    assert result.total_replenishment_quantity == 0


def test_zero_available_stock_requires_replenishment():
    service = make_service(
        [make_inventory(quantity=0, reserved=0, safety_stock=10)],
        [make_forecast(average_daily_demand="5")],
    )

    result = service.generate_recommendations()
    item = result.recommendations[0]

    assert item.available_stock == 0
    assert item.replenishment_quantity == 70


def test_fractional_target_stock_rounds_up():
    service = make_service(
        [make_inventory(quantity=10, reserved=0, safety_stock=0)],
        [make_forecast(average_daily_demand="1.01")],
    )

    result = service.generate_recommendations()
    item = result.recommendations[0]

    # 1.01 * 12 = 12.12
    # 12.12 - 10 = 2.12 -> ceil = 3
    assert item.target_stock == Decimal("12.12")
    assert item.replenishment_quantity == 3


def test_missing_forecast_raises_error():
    service = make_service(
        [
            make_inventory("OZON", "SKU-105"),
            make_inventory("WB", "SKU-106"),
        ],
        [make_forecast("OZON", "SKU-105")],
    )

    with pytest.raises(ValueError, match="do not match"):
        service.generate_recommendations()


def test_missing_inventory_raises_error():
    service = make_service(
        [make_inventory("OZON", "SKU-105")],
        [
            make_forecast("OZON", "SKU-105"),
            make_forecast("WB", "SKU-106"),
        ],
    )

    with pytest.raises(ValueError, match="do not match"):
        service.generate_recommendations()


def test_empty_inventory_and_forecast_return_empty_overview():
    service = make_service([], [])

    result = service.generate_recommendations()

    assert result.total_products == 0
    assert result.products_to_replenish == 0
    assert result.total_replenishment_quantity == 0
    assert result.recommendations == []


def test_reserved_stock_cannot_exceed_physical_stock():
    with pytest.raises(ValueError):
        make_inventory(quantity=5, reserved=6)


def test_zero_demand_still_preserves_safety_stock():
    service = make_service(
        [make_inventory(quantity=5, reserved=0, safety_stock=10)],
        [make_forecast(average_daily_demand="0")],
    )

    result = service.generate_recommendations()
    item = result.recommendations[0]

    assert item.target_stock == Decimal("10")
    assert item.replenishment_quantity == 5


def test_recommendation_totals_are_consistent():
    service = make_service(
        [
            make_inventory("OZON", "SKU-105", 10, 0, 5),
            make_inventory("WB", "SKU-106", 20, 0, 10),
        ],
        [
            make_forecast("OZON", "SKU-105", "5"),
            make_forecast("WB", "SKU-106", "4"),
        ],
    )

    result = service.generate_recommendations()

    expected_total = sum(
        item.replenishment_quantity
        for item in result.recommendations
    )

    expected_count = sum(
        1 for item in result.recommendations
        if item.replenishment_quantity > 0
    )

    assert result.total_replenishment_quantity == expected_total
    assert result.products_to_replenish == expected_count
    assert result.total_products == len(result.recommendations)
