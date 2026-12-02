
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Product(BaseModel):
    """
    Product model for Ozon and Wildberries.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    sku: str = Field(min_length=1)

    name: str = Field(min_length=1)

    marketplace: Literal["OZON", "WB"]

    category: str | None = None

    price: Decimal = Field(ge=0)

    currency: str = "RUB"

    is_active: bool = True
