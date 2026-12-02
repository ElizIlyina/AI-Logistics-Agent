
from backend.app.services.order_service import OrderService
from backend.app.schemas.order import Order


def test_order_service_returns_ten_orders():
    service = OrderService()

    orders = service.get_all_orders()

    assert len(orders) == 10


def test_order_service_contains_both_marketplaces():
    service = OrderService()

    orders = service.get_all_orders()

    marketplaces = {
        order.marketplace for order in orders
    }

    assert marketplaces == {"OZON", "WB"}


def test_order_service_contains_unique_order_ids():
    service = OrderService()

    orders = service.get_all_orders()

    order_ids = [
        order.order_id for order in orders
    ]

    assert len(order_ids) == len(set(order_ids))


def test_order_service_returns_order_objects():
    service = OrderService()

    orders = service.get_all_orders()

    assert all(
        isinstance(order, Order)
        for order in orders
    )
