
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ReplenishmentItem(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    marketplace: Literal["OZON", "WB"]
    sku: str = Field(min_length=1)

    available_stock: int = Field(ge=0)
    safety_stock: int = Field(ge=0)

    average_daily_demand: Decimal = Field(ge=0)

    lead_time_days: int = Field(gt=0)
    review_period_days: int = Field(gt=0)

    target_stock: Decimal = Field(ge=0)
    replenishment_quantity: int = Field(ge=0)


class ReplenishmentOverview(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_products: int = Field(ge=0)
    products_to_replenish: int = Field(ge=0)
    total_replenishment_quantity: int = Field(ge=0)

    recommendations: list[ReplenishmentItem] = Field(
        default_factory=list
    )
