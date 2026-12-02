
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Risk(BaseModel):
    model_config = ConfigDict(extra="forbid")

    order_id: str = Field(min_length=1)

    marketplace: Literal["OZON", "WB"]

    risk_type: Literal[
    "OVERDUE_DELIVERY",
    "DELIVERY_DEADLINE_APPROACHING",
    "ORDER_INCIDENT"
]

    priority: Literal["HIGH", "MEDIUM"]

    description: str = Field(min_length=1)

    detected_at: datetime


class RiskSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_risks: int = Field(ge=0)

    high_risks: int = Field(ge=0)

    medium_risks: int = Field(ge=0)

    risks: list[Risk]
