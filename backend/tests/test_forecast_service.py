
from datetime import date
from decimal import Decimal

from backend.app.schemas.sales_history import SalesHistory
from backend.app.services.forecast_service import ForecastService


class FakeSalesHistoryAdapter:
    """Returns predefined sales records for tests."""

    def __init__(self, records):
        self.records = records

    def get_all_sales(self):
        return self.records


def create_record(sale_date, marketplace, sku, quantity):
    return SalesHistory(
        date=date.fromisoformat(sale_date),
        marketplace=marketplace,
        sku=sku,
        quantity_sold=quantity,
        unit_price=Decimal("100.00")
    )


def test_forecast_calculates_correct_demand():
    records = [
        create_record("2026-11-01", "OZON", "SKU-105", 2),
        create_record("2026-11-02", "OZON", "SKU-105", 4),
        create_record("2026-11-03", "OZON", "SKU-105", 6),
    ]

    service = ForecastService(
        adapter=FakeSalesHistoryAdapter(records)
    )

    result = service.generate_forecast()

    assert result.total_products == 1
    assert result.historical_period_days == 3

    forecast = result.forecasts[0]

    assert forecast.marketplace == "OZON"
    assert forecast.sku == "SKU-105"
    assert forecast.total_units_sold == 12
    assert forecast.average_daily_demand == Decimal("4")
    assert forecast.forecast_7_days == Decimal("28.00")
    assert forecast.forecast_14_days == Decimal("56.00")
    assert forecast.forecast_30_days == Decimal("120.00")


def test_same_sku_on_different_marketplaces_is_separated():
    records = [
        create_record("2026-11-01", "OZON", "SKU-105", 2),
        create_record("2026-11-01", "WB", "SKU-105", 5),
    ]

    service = ForecastService(
        adapter=FakeSalesHistoryAdapter(records)
    )

    result = service.generate_forecast()

    assert result.total_products == 2

    ozon_forecast = next(
        item for item in result.forecasts
        if item.marketplace == "OZON"
    )

    wb_forecast = next(
        item for item in result.forecasts
        if item.marketplace == "WB"
    )

    assert ozon_forecast.total_units_sold == 2
    assert wb_forecast.total_units_sold == 5


def test_multiple_records_on_same_day_count_as_one_day():
    records = [
        create_record("2026-11-01", "OZON", "SKU-105", 2),
        create_record("2026-11-01", "OZON", "SKU-105", 3),
        create_record("2026-11-02", "OZON", "SKU-105", 5),
    ]

    service = ForecastService(
        adapter=FakeSalesHistoryAdapter(records)
    )

    result = service.generate_forecast()
    forecast = result.forecasts[0]

    assert forecast.total_units_sold == 10
    assert forecast.historical_days == 2
    assert forecast.average_daily_demand == Decimal("5")


def test_empty_sales_history_returns_empty_forecast():
    service = ForecastService(
        adapter=FakeSalesHistoryAdapter([])
    )

    result = service.generate_forecast()

    assert result.total_products == 0
    assert result.historical_period_days == 0
    assert result.forecasts == []


def test_zero_sales_days_are_included_in_average_demand():
    records = [
        create_record("2026-11-01", "OZON", "SKU-105", 9),
        create_record("2026-11-02", "OZON", "SKU-105", 0),
        create_record("2026-11-03", "OZON", "SKU-105", 0),
    ]

    service = ForecastService(
        adapter=FakeSalesHistoryAdapter(records)
    )

    result = service.generate_forecast()
    forecast = result.forecasts[0]

    assert forecast.total_units_sold == 9
    assert forecast.historical_days == 3
    assert forecast.average_daily_demand == Decimal("3")
    assert forecast.forecast_7_days == Decimal("21.00")


def test_forecast_uses_half_up_rounding():
    records = [
        create_record("2026-11-01", "OZON", "SKU-105", 1),
        create_record("2026-11-02", "OZON", "SKU-105", 0),
        create_record("2026-11-03", "OZON", "SKU-105", 0),
        create_record("2026-11-04", "OZON", "SKU-105", 0),
        create_record("2026-11-05", "OZON", "SKU-105", 0),
        create_record("2026-11-06", "OZON", "SKU-105", 0),
        create_record("2026-11-07", "OZON", "SKU-105", 0),
        create_record("2026-11-08", "OZON", "SKU-105", 0),
    ]

    service = ForecastService(
        adapter=FakeSalesHistoryAdapter(records)
    )

    result = service.generate_forecast()
    forecast = result.forecasts[0]

    assert forecast.average_daily_demand == Decimal("0.125")
    assert forecast.forecast_7_days == Decimal("0.88")
    assert forecast.forecast_14_days == Decimal("1.75")
    assert forecast.forecast_30_days == Decimal("3.75")


def test_different_skus_in_same_marketplace_are_isolated():
    records = [
        create_record("2026-11-01", "OZON", "SKU-105", 2),
        create_record("2026-11-02", "OZON", "SKU-105", 3),
        create_record("2026-11-01", "OZON", "SKU-106", 10),
        create_record("2026-11-02", "OZON", "SKU-106", 20),
    ]

    service = ForecastService(
        adapter=FakeSalesHistoryAdapter(records)
    )

    result = service.generate_forecast()

    assert result.total_products == 2

    sku_105 = next(
        item for item in result.forecasts
        if item.sku == "SKU-105"
    )

    sku_106 = next(
        item for item in result.forecasts
        if item.sku == "SKU-106"
    )

    assert sku_105.total_units_sold == 5
    assert sku_106.total_units_sold == 30

    assert sku_105.average_daily_demand == Decimal("2.5")
    assert sku_106.average_daily_demand == Decimal("15")


def test_forecast_is_independent_of_input_record_order():
    records = [
        create_record("2026-11-01", "OZON", "SKU-105", 2),
        create_record("2026-11-02", "OZON", "SKU-105", 4),
        create_record("2026-11-01", "WB", "SKU-105", 5),
        create_record("2026-11-02", "WB", "SKU-108", 8),
    ]

    normal_service = ForecastService(
        adapter=FakeSalesHistoryAdapter(records)
    )

    reversed_service = ForecastService(
        adapter=FakeSalesHistoryAdapter(list(reversed(records)))
    )

    normal_result = normal_service.generate_forecast()
    reversed_result = reversed_service.generate_forecast()

    assert normal_result.model_dump() == reversed_result.model_dump()
