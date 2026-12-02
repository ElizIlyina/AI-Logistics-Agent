
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


OrderStatus = Literal[
    "NEW",
    "AWAITING_PACKAGING",
    "AWAITING_DELIVER",
    "IN_DELIVERY",
    "DELIVERED",
    "CANCELLED",
]


class OrderStatusUpdateRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    new_status: OrderStatus
    reason: str | None = Field(default=None, min_length=1, max_length=500)


class OrderCancellationRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    reason: str = Field(min_length=3, max_length=500)


class OrderStatusHistoryItem(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    order_id: str = Field(min_length=1)
    marketplace: Literal["OZON", "WB"]

    previous_status: OrderStatus
    new_status: OrderStatus

    changed_at: datetime
    reason: str | None = None

    @field_validator("changed_at")
    @classmethod
    def validate_timezone(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "Timestamp must include timezone information"
            )
        return value
