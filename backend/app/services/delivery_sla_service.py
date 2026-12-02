

from datetime import datetime, timedelta, timezone

from backend.app.schemas.delivery import (
    DeliveryMarketplacesResponse,
    DeliveryOrderSLA,
    DeliveryOverview,
    MarketplaceDeliveryStats,
)
from backend.app.services.order_service import OrderService


class DeliverySLAService:
    RISK_WINDOW_HOURS = 24

    def __init__(self, order_service=None):
        self.order_service = order_service or OrderService()

    @staticmethod
    def _hours_between(start: datetime, end: datetime) -> float:
        seconds = (end - start).total_seconds()
        return round(seconds / 3600, 2)

    def get_delivery_orders(
        self,
        marketplace: str | None = None,
        now: datetime | None = None,
    ) -> list[DeliveryOrderSLA]:

        current_time = now or datetime.now(timezone.utc)

        if (
            current_time.tzinfo is None
            or current_time.utcoffset() is None
        ):
            raise ValueError(
                "Current time must include timezone information"
            )

        orders = self.order_service.get_all_orders()

        if marketplace is not None:
            marketplace = marketplace.upper()

            if marketplace not in {"OZON", "WB"}:
                raise ValueError(
                    "Marketplace must be OZON or WB"
                )

            orders = [
                order
                for order in orders
                if order.marketplace == marketplace
            ]

        result = []

        for order in orders:
            deadline = order.delivery_deadline

            delivered_at = None
            delivery_time_hours = None
            delay_hours = None
            hours_until_deadline = None

            # Cancelled orders are excluded from SLA.
            if order.status == "CANCELLED":
                sla_status = "EXCLUDED"

            # Orders without a deadline cannot be evaluated.
            elif deadline is None:
                sla_status = "MISSING_DEADLINE"

            # Evaluate completed deliveries.
            elif order.status == "DELIVERED":
                delivered_at = order.updated_at

                delivery_time_hours = max(
                    0,
                    self._hours_between(
                        order.created_at,
                        delivered_at,
                    ),
                )

                if delivered_at <= deadline:
                    sla_status = "ON_TIME"
                else:
                    sla_status = "LATE"

                    delay_hours = self._hours_between(
                        deadline,
                        delivered_at,
                    )

            # Evaluate active orders.
            else:
                hours_until_deadline = self._hours_between(
                    current_time,
                    deadline,
                )

                if current_time > deadline:
                    sla_status = "OVERDUE"

                    delay_hours = self._hours_between(
                        deadline,
                        current_time,
                    )

                elif (
                    deadline - current_time
                    <= timedelta(hours=self.RISK_WINDOW_HOURS)
                ):
                    sla_status = "AT_RISK"

                else:
                    sla_status = "ON_TRACK"

            result.append(
                DeliveryOrderSLA(
                    order_id=order.order_id,
                    marketplace=order.marketplace,
                    fulfillment_type=order.fulfillment_type,
                    order_status=order.status,
                    sla_status=sla_status,
                    delivery_deadline=deadline,
                    delivered_at=delivered_at,
                    delivery_time_hours=delivery_time_hours,
                    delay_hours=delay_hours,
                    hours_until_deadline=hours_until_deadline,
                )
            )

        return result

    def get_overview(
        self,
        marketplace: str | None = None,
        now: datetime | None = None,
    ) -> DeliveryOverview:

        delivery_orders = self.get_delivery_orders(
            marketplace=marketplace,
            now=now,
        )

        total_orders = len(delivery_orders)

        delivered = [
            order
            for order in delivery_orders
            if order.order_status == "DELIVERED"
        ]

        on_time = [
            order
            for order in delivery_orders
            if order.sla_status == "ON_TIME"
        ]

        late = [
            order
            for order in delivery_orders
            if order.sla_status == "LATE"
        ]

        overdue = [
            order
            for order in delivery_orders
            if order.sla_status == "OVERDUE"
        ]

        at_risk = [
            order
            for order in delivery_orders
            if order.sla_status == "AT_RISK"
        ]

        missing_deadline = [
            order
            for order in delivery_orders
            if order.sla_status == "MISSING_DEADLINE"
        ]

        excluded = [
            order
            for order in delivery_orders
            if order.sla_status == "EXCLUDED"
        ]

        evaluated_deliveries = len(on_time) + len(late)

        if evaluated_deliveries > 0:
            on_time_rate = round(
                len(on_time) / evaluated_deliveries * 100,
                2,
            )
        else:
            on_time_rate = 0.0

        delivery_times = [
            order.delivery_time_hours
            for order in delivered
            if order.delivery_time_hours is not None
        ]

        if delivery_times:
            average_delivery_time = round(
                sum(delivery_times) / len(delivery_times),
                2,
            )
        else:
            average_delivery_time = None

        return DeliveryOverview(
            total_orders=total_orders,
            delivered_orders=len(delivered),
            sla_evaluated_deliveries=evaluated_deliveries,
            on_time_deliveries=len(on_time),
            late_deliveries=len(late),
            on_time_rate=on_time_rate,
            average_delivery_time_hours=average_delivery_time,
            overdue_orders=len(overdue),
            at_risk_orders=len(at_risk),
            missing_deadline_orders=len(missing_deadline),
            excluded_orders=len(excluded),
        )

    def get_marketplace_stats(
        self,
        now: datetime | None = None,
    ) -> DeliveryMarketplacesResponse:

        stats = []

        for marketplace in ("OZON", "WB"):
            overview = self.get_overview(
                marketplace=marketplace,
                now=now,
            )

            stats.append(
                MarketplaceDeliveryStats(
                    marketplace=marketplace,
                    total_orders=overview.total_orders,
                    delivered_orders=overview.delivered_orders,
                    on_time_deliveries=overview.on_time_deliveries,
                    late_deliveries=overview.late_deliveries,
                    on_time_rate=overview.on_time_rate,
                    overdue_orders=overview.overdue_orders,
                    at_risk_orders=overview.at_risk_orders,
                )
            )

        return DeliveryMarketplacesResponse(
            success=True,
            marketplaces=stats,
        )

