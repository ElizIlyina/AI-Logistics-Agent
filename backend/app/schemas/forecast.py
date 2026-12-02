
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ForecastItem(BaseModel):
    """
    Forecast for one SKU on one marketplace.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    marketplace: Literal["OZON", "WB"]
    sku: str = Field(min_length=1)

    historical_days: int = Field(gt=0)
    total_units_sold: int = Field(ge=0)

    average_daily_demand: Decimal = Field(ge=0)

    forecast_7_days: Decimal = Field(ge=0)
    forecast_14_days: Decimal = Field(ge=0)
    forecast_30_days: Decimal = Field(ge=0)


class ForecastOverview(BaseModel):
    """
    Overall demand forecasting response.
    """

    model_config = ConfigDict(
        extra="forbid"
    )

    total_products: int = Field(ge=0)
    historical_period_days: int = Field(ge=0)

    forecasts: list[ForecastItem] = Field(
        default_factory=list
    )
