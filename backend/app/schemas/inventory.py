
from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
    computed_field
)


class Inventory(BaseModel):
    """
    Inventory model for Ozon and Wildberries.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    marketplace: Literal["OZON", "WB"]

    sku: str = Field(min_length=1)

    warehouse_id: str = Field(min_length=1)

    quantity: int = Field(ge=0)

    reserved_quantity: int = Field(ge=0)

    safety_stock: int = Field(ge=0)

    updated_at: datetime

    @field_validator("updated_at")
    @classmethod
    def validate_timezone(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(
                "Timestamp must include timezone information"
            )
        return value

    @model_validator(mode="after")
    def validate_reserved_quantity(self):
        if self.reserved_quantity > self.quantity:
            raise ValueError(
                "Reserved quantity cannot exceed physical quantity"
            )
        return self

    @computed_field
    @property
    def available_stock(self) -> int:
        return self.quantity - self.reserved_quantity
