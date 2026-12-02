
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


DeliverySLAStatus = Literal[
    "ON_TIME",
    "LATE",
    "OVERDUE",
    "AT_RISK",
    "ON_TRACK",
    "EXCLUDED",
    "MISSING_DEADLINE",
]


class DeliveryOrderSLA(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_id: str
    marketplace: Literal["OZON", "WB"]
    fulfillment_type: Literal["FBS", "FBO"]
    order_status: Literal[
        "NEW",
        "AWAITING_PACKAGING",
        "AWAITING_DELIVER",
        "IN_DELIVERY",
        "DELIVERED",
        "CANCELLED",
    ]

    sla_status: DeliverySLAStatus

    delivery_deadline: datetime | None = None
    delivered_at: datetime | None = None

    delivery_time_hours: float | None = Field(default=None, ge=0)
    delay_hours: float | None = Field(default=None, ge=0)
    hours_until_deadline: float | None = None


class DeliveryOverview(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_orders: int = Field(ge=0)
    delivered_orders: int = Field(ge=0)

    sla_evaluated_deliveries: int = Field(ge=0)
    on_time_deliveries: int = Field(ge=0)
    late_deliveries: int = Field(ge=0)

    on_time_rate: float = Field(ge=0, le=100)
    average_delivery_time_hours: float | None = Field(
        default=None,
        ge=0,
    )

    overdue_orders: int = Field(ge=0)
    at_risk_orders: int = Field(ge=0)
    missing_deadline_orders: int = Field(ge=0)
    excluded_orders: int = Field(ge=0)


class DeliveryOverviewResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = True
    overview: DeliveryOverview


class DeliveryOrdersResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = True
    total: int = Field(ge=0)
    orders: list[DeliveryOrderSLA]


class MarketplaceDeliveryStats(BaseModel):
    model_config = ConfigDict(extra="forbid")

    marketplace: Literal["OZON", "WB"]
    total_orders: int = Field(ge=0)
    delivered_orders: int = Field(ge=0)
    on_time_deliveries: int = Field(ge=0)
    late_deliveries: int = Field(ge=0)
    on_time_rate: float = Field(ge=0, le=100)
    overdue_orders: int = Field(ge=0)
    at_risk_orders: int = Field(ge=0)


class DeliveryMarketplacesResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    success: bool = True
    marketplaces: list[MarketplaceDeliveryStats]
