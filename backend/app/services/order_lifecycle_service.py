
from datetime import datetime, timezone

from backend.app.schemas.order import Order
from backend.app.schemas.order_lifecycle import OrderStatusHistoryItem
from backend.app.services.order_service import OrderService
from backend.app.services.order_state_repository import OrderStateRepository


ALLOWED_TRANSITIONS = {
    "NEW": {"AWAITING_PACKAGING", "CANCELLED"},
    "AWAITING_PACKAGING": {"AWAITING_DELIVER", "CANCELLED"},
    "AWAITING_DELIVER": {"IN_DELIVERY", "CANCELLED"},
    "IN_DELIVERY": {"DELIVERED"},
    "DELIVERED": set(),
    "CANCELLED": set(),
}


class OrderLifecycleService:

    def __init__(
        self,
        order_service: OrderService | None = None,
        repository: OrderStateRepository | None = None,
    ):
        self.repository = repository or OrderStateRepository()

        self.order_service = order_service or OrderService(
            state_repository=self.repository
        )

    def get_order(
        self,
        order_id: str,
        marketplace: str | None = None,
    ) -> Order:
        orders = self.order_service.get_all_orders()

        matching_orders = [
            order
            for order in orders
            if order.order_id == order_id
            and (
                marketplace is None
                or order.marketplace == marketplace
            )
        ]

        if not matching_orders:
            raise ValueError(f"Order not found: {order_id}")

        if len(matching_orders) > 1:
            raise ValueError(
                "Order ID is not unique. Specify marketplace."
            )

        return matching_orders[0]

    def update_status(
        self,
        order_id: str,
        new_status: str,
        reason: str | None = None,
        marketplace: str | None = None,
    ) -> Order:
        order = self.get_order(order_id, marketplace)

        if new_status not in ALLOWED_TRANSITIONS:
            raise ValueError(f"Unsupported order status: {new_status}")

        if new_status == "CANCELLED":
            if reason is None or len(reason.strip()) < 3:
                raise ValueError(
                    "Cancellation reason must contain at least 3 characters"
                )
            reason = reason.strip()

        if (
            order.status == "CANCELLED"
            and new_status == "CANCELLED"
            and order.incident == reason
        ):
            return order

        if order.status == new_status:
            raise ValueError(
                f"Order is already in status: {new_status}"
            )

        allowed_statuses = ALLOWED_TRANSITIONS[order.status]

        if new_status not in allowed_statuses:
            raise ValueError(
                f"Transition from {order.status} "
                f"to {new_status} is not allowed"
            )

        changed_at = datetime.now(timezone.utc)

        self.repository.save_transition(
            order_id=order.order_id,
            marketplace=order.marketplace,
            previous_status=order.status,
            new_status=new_status,
            changed_at=changed_at.isoformat(),
            reason=reason,
        )

        return self.get_order(
            order_id=order_id,
            marketplace=order.marketplace,
        )

    def cancel_order(
        self,
        order_id: str,
        reason: str,
        marketplace: str | None = None,
    ) -> Order:
        return self.update_status(
            order_id=order_id,
            new_status="CANCELLED",
            reason=reason,
            marketplace=marketplace,
        )

    def get_order_history(
        self,
        order_id: str,
        marketplace: str | None = None,
    ) -> list[OrderStatusHistoryItem]:
        history = self.repository.get_order_history(
            order_id=order_id,
            marketplace=marketplace,
        )

        return [
            OrderStatusHistoryItem(**item)
            for item in history
        ]
