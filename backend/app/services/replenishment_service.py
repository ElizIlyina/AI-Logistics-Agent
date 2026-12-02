
from decimal import Decimal, ROUND_CEILING

from backend.app.services.inventory_service import InventoryService
from backend.app.services.forecast_service import ForecastService

from backend.app.schemas.replenishment import (
    ReplenishmentItem,
    ReplenishmentOverview,
)


class ReplenishmentService:
    LEAD_TIME_DAYS = 5
    REVIEW_PERIOD_DAYS = 7

    def __init__(
        self,
        inventory_service=None,
        forecast_service=None,
    ):
        self.inventory_service = (
            inventory_service or InventoryService()
        )
        self.forecast_service = (
            forecast_service or ForecastService()
        )

    def generate_recommendations(self) -> ReplenishmentOverview:
        inventory_records = (
            self.inventory_service.get_all_inventory()
        )

        forecast_overview = (
            self.forecast_service.generate_forecast()
        )

        inventory_map = {
            (item.marketplace, item.sku): item
            for item in inventory_records
        }

        forecast_map = {
            (item.marketplace, item.sku): item
            for item in forecast_overview.forecasts
        }

        if set(inventory_map) != set(forecast_map):
            missing_forecasts = set(inventory_map) - set(forecast_map)
            missing_inventory = set(forecast_map) - set(inventory_map)

            raise ValueError(
                "Inventory and forecast data do not match. "
                f"Missing forecasts: {sorted(missing_forecasts)}. "
                f"Missing inventory: {sorted(missing_inventory)}."
            )

        recommendations = []

        for key in sorted(inventory_map):
            inventory = inventory_map[key]
            forecast = forecast_map[key]

            available_stock = inventory.available_stock
            average_daily_demand = forecast.average_daily_demand

            planning_days = (
                self.LEAD_TIME_DAYS + self.REVIEW_PERIOD_DAYS
            )

            target_stock = (
                average_daily_demand * Decimal(planning_days)
                + Decimal(inventory.safety_stock)
            )

            replenishment_quantity = max(
                0,
                int(
                    (target_stock - Decimal(available_stock))
                    .to_integral_value(rounding=ROUND_CEILING)
                )
            )

            recommendations.append(
                ReplenishmentItem(
                    marketplace=inventory.marketplace,
                    sku=inventory.sku,
                    available_stock=available_stock,
                    safety_stock=inventory.safety_stock,
                    average_daily_demand=average_daily_demand,
                    lead_time_days=self.LEAD_TIME_DAYS,
                    review_period_days=self.REVIEW_PERIOD_DAYS,
                    target_stock=target_stock,
                    replenishment_quantity=replenishment_quantity,
                )
            )

        products_to_replenish = sum(
            1
            for item in recommendations
            if item.replenishment_quantity > 0
        )

        total_replenishment_quantity = sum(
            item.replenishment_quantity
            for item in recommendations
        )

        return ReplenishmentOverview(
            total_products=len(recommendations),
            products_to_replenish=products_to_replenish,
            total_replenishment_quantity=total_replenishment_quantity,
            recommendations=recommendations,
        )
