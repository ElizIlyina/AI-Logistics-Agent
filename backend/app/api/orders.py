
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from backend.app.schemas.order_lifecycle import (
    OrderStatusUpdateRequest,
    OrderCancellationRequest,
)
from backend.app.services.order_service import OrderService
from backend.app.services.order_lifecycle_service import OrderLifecycleService


router = APIRouter()

order_service = OrderService()

order_lifecycle_service = OrderLifecycleService(
    order_service=order_service,
    repository=order_service.state_repository,
)


def handle_order_error(error: ValueError):
    message = str(error)

    if message.startswith("Order not found"):
        raise HTTPException(status_code=404, detail=message)

    if "Cancellation reason" in message:
        raise HTTPException(status_code=422, detail=message)

    raise HTTPException(status_code=409, detail=message)


@router.get("/orders")
def get_orders():
    orders = order_service.get_all_orders()

    return {
        "success": True,
        "total": len(orders),
        "orders": orders,
    }


@router.get("/orders/{order_id}")
def get_order(
    order_id: str,
    marketplace: Literal["OZON", "WB"] | None = Query(default=None),
):
    try:
        order = order_lifecycle_service.get_order(
            order_id=order_id,
            marketplace=marketplace,
        )

        return {
            "success": True,
            "order": order,
        }

    except ValueError as error:
        handle_order_error(error)


@router.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: str,
    request: OrderStatusUpdateRequest,
    marketplace: Literal["OZON", "WB"] | None = Query(default=None),
):
    try:
        order = order_lifecycle_service.update_status(
            order_id=order_id,
            new_status=request.new_status,
            reason=request.reason,
            marketplace=marketplace,
        )

        return {
            "success": True,
            "message": "Order status updated successfully",
            "order": order,
        }

    except ValueError as error:
        handle_order_error(error)


@router.post("/orders/{order_id}/cancel")
def cancel_order(
    order_id: str,
    request: OrderCancellationRequest,
    marketplace: Literal["OZON", "WB"] | None = Query(default=None),
):
    try:
        order = order_lifecycle_service.cancel_order(
            order_id=order_id,
            reason=request.reason,
            marketplace=marketplace,
        )

        return {
            "success": True,
            "message": "Order cancelled successfully",
            "order": order,
        }

    except ValueError as error:
        handle_order_error(error)


@router.get("/orders/{order_id}/history")
def get_order_history(
    order_id: str,
    marketplace: Literal["OZON", "WB"] | None = Query(default=None),
):
    try:
        order_lifecycle_service.get_order(
            order_id=order_id,
            marketplace=marketplace,
        )

        history = order_lifecycle_service.get_order_history(
            order_id=order_id,
            marketplace=marketplace,
        )

        return {
            "success": True,
            "total": len(history),
            "history": history,
        }

    except ValueError as error:
        handle_order_error(error)
