
from typing import Literal

from fastapi import APIRouter, Query

from backend.app.schemas.delivery import (
    DeliveryOverviewResponse,
    DeliveryOrdersResponse,
    DeliveryMarketplacesResponse,
)
from backend.app.services.delivery_sla_service import DeliverySLAService


router = APIRouter()


@router.get(
    "/overview",
    response_model=DeliveryOverviewResponse,
)
def get_delivery_overview(
    marketplace: Literal["OZON", "WB"] | None = Query(default=None),
):
    service = DeliverySLAService()

    overview = service.get_overview(
        marketplace=marketplace,
    )

    return DeliveryOverviewResponse(
        success=True,
        overview=overview,
    )


@router.get(
    "/orders",
    response_model=DeliveryOrdersResponse,
)
def get_delivery_orders(
    marketplace: Literal["OZON", "WB"] | None = Query(default=None),
):
    service = DeliverySLAService()

    orders = service.get_delivery_orders(
        marketplace=marketplace,
    )

    return DeliveryOrdersResponse(
        success=True,
        total=len(orders),
        orders=orders,
    )


@router.get(
    "/marketplaces",
    response_model=DeliveryMarketplacesResponse,
)
def get_delivery_marketplaces():
    service = DeliverySLAService()

    return service.get_marketplace_stats()
