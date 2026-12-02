
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


class OrderItem(BaseModel):
    """
    Product item inside an order.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    sku: str = Field(min_length=1)

    quantity: int = Field(gt=0)

    unit_price: Decimal = Field(ge=0)


class Order(BaseModel):
    """
    Unified order model for Ozon and Wildberries.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    order_id: str = Field(min_length=1)

    marketplace: Literal["OZON", "WB"]

    fulfillment_type: Literal["FBS", "FBO"]

    status: Literal[
        "NEW",
        "AWAITING_PACKAGING",
        "AWAITING_DELIVER",
        "IN_DELIVERY",
        "DELIVERED",
        "CANCELLED"
    ]

    created_at: datetime
    updated_at: datetime
    delivery_deadline: datetime | None = None

    warehouse: str | None = None
    tracking_number: str | None = None
    incident: str | None = None

    # Product items inside the order
    items: list[OrderItem] = Field(default_factory=list)

    @field_validator(
        "created_at",
        "updated_at",
        "delivery_deadline"
    )
    @classmethod
    def validate_timezone(cls, value):
        if value is not None:
            if value.tzinfo is None or value.utcoffset() is None:
                raise ValueError(
                    "Timestamp must include timezone information"
                )
        return value
