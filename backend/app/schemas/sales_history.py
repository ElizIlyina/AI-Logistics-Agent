
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class SalesHistory(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    date: date
    marketplace: Literal["OZON", "WB"]
    sku: str = Field(min_length=1)
    quantity_sold: int = Field(ge=0)
    unit_price: Decimal = Field(ge=0)
