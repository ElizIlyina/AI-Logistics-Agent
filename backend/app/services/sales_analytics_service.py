
from datetime import date, timedelta

from backend.app.services.order_service import OrderService


class SalesAnalyticsService:
    """
    Calculates order analytics for Ozon and Wildberries.
    """

    def __init__(self):
        self.order_service = OrderService()

    def get_overview(
        self,
        marketplace: str | None = None,
        date_from: date | None = None,
        date_to: date | None = None
    ) -> dict:

        if date_from and date_to and date_from > date_to:
            raise ValueError("date_from cannot be later than date_to")

        orders = self.order_service.get_all_orders()

        # Filter by marketplace
        if marketplace is not None:
            orders = [
                order for order in orders
                if order.marketplace == marketplace
            ]

        # Filter by date range
        if date_from is not None:
            orders = [
                order for order in orders
                if order.created_at.date() >= date_from
            ]

        if date_to is not None:
            orders = [
                order for order in orders
                if order.created_at.date() <= date_to
            ]

        total_orders = len(orders)

        marketplace_counts = {
            "OZON": 0,
            "WB": 0
        }

        status_counts = {}

        fulfillment_counts = {
            "FBS": 0,
            "FBO": 0
        }

        for order in orders:
            marketplace_counts[order.marketplace] += 1

            status = getattr(order.status, "value", order.status)
            status_counts[status] = status_counts.get(status, 0) + 1

            fulfillment_counts[order.fulfillment_type] += 1

        delivered_orders = status_counts.get("DELIVERED", 0)
        cancelled_orders = status_counts.get("CANCELLED", 0)

        active_orders = (
            total_orders - delivered_orders - cancelled_orders
        )

        incident_orders = sum(
            1 for order in orders if order.incident
        )

        # Build daily order statistics
        orders_by_date = {}

        if date_from is not None and date_to is not None:
            current_date = date_from

            while current_date <= date_to:
                orders_by_date[current_date.isoformat()] = 0
                current_date += timedelta(days=1)

        for order in orders:
            order_date = order.created_at.date().isoformat()
            orders_by_date[order_date] = (
                orders_by_date.get(order_date, 0) + 1
            )

        orders_by_date = dict(sorted(orders_by_date.items()))

        return {
            "total_orders": total_orders,
            "delivered_orders": delivered_orders,
            "cancelled_orders": cancelled_orders,
            "active_orders": active_orders,
            "incident_orders": incident_orders,
            "orders_by_marketplace": marketplace_counts,
            "orders_by_status": status_counts,
            "orders_by_fulfillment": fulfillment_counts,
            "orders_by_date": orders_by_date
        }
