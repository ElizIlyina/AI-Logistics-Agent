
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

from backend.app.adapters.sales_history_adapter import (
    SalesHistoryAdapter
)
from backend.app.schemas.forecast import (
    ForecastItem,
    ForecastOverview
)


class ForecastService:
    def __init__(self, adapter=None):
        self.adapter = adapter or SalesHistoryAdapter()

    def generate_forecast(self) -> ForecastOverview:
        sales_records = self.adapter.get_all_sales()

        if not sales_records:
            return ForecastOverview(
                total_products=0,
                historical_period_days=0,
                forecasts=[]
            )

        grouped_sales = defaultdict(list)

        for record in sales_records:
            key = (record.marketplace, record.sku)
            grouped_sales[key].append(record)

        forecasts = []

        for (marketplace, sku), records in sorted(
            grouped_sales.items()
        ):
            total_units_sold = sum(
                record.quantity_sold for record in records
            )

            historical_days = len(
                {record.date for record in records}
            )

            if historical_days == 0:
                continue

            average_daily_demand = (
                Decimal(total_units_sold) / Decimal(historical_days)
            )

            forecast_7 = self._calculate_forecast(
                average_daily_demand, 7
            )
            forecast_14 = self._calculate_forecast(
                average_daily_demand, 14
            )
            forecast_30 = self._calculate_forecast(
                average_daily_demand, 30
            )

            forecasts.append(
                ForecastItem(
                    marketplace=marketplace,
                    sku=sku,
                    historical_days=historical_days,
                    total_units_sold=total_units_sold,
                    average_daily_demand=average_daily_demand,
                    forecast_7_days=forecast_7,
                    forecast_14_days=forecast_14,
                    forecast_30_days=forecast_30
                )
            )

        historical_period_days = max(
            len({record.date for record in sales_records}),
            1
        )

        return ForecastOverview(
            total_products=len(forecasts),
            historical_period_days=historical_period_days,
            forecasts=forecasts
        )

    @staticmethod
    def _calculate_forecast(
        average_daily_demand: Decimal,
        days: int
    ) -> Decimal:
        forecast = average_daily_demand * Decimal(days)

        return forecast.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )
