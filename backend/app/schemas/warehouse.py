
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class WarehouseItem(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    marketplace: Literal["OZON", "WB"]
    warehouse_id: str = Field(min_length=1)

    total_products: int = Field(ge=0)
    physical_stock: int = Field(ge=0)
    reserved_stock: int = Field(ge=0)
    available_stock: int = Field(ge=0)

    low_stock_products: int = Field(ge=0)
    normal_stock_products: int = Field(ge=0)


class WarehouseOverview(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_warehouses: int = Field(ge=0)
    total_products: int = Field(ge=0)

    physical_stock: int = Field(ge=0)
    reserved_stock: int = Field(ge=0)
    available_stock: int = Field(ge=0)

    low_stock_products: int = Field(ge=0)

    warehouses: list[WarehouseItem] = Field(
        default_factory=list
    )
