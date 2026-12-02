from datetime import datetime
from decimal import Decimal
from typing import Literal


from pydantic import BaseModel, Field



DirectorStatus = Literal["HEALTHY", "WARNING", "CRITICAL"]
RecommendationPriority = Literal["HIGH", "MEDIUM", "LOW"]


class DirectorMetrics(BaseModel):
    total_orders: int = Field(ge=0)
    active_orders: int = Field(ge=0)
    delivered_orders: int = Field(ge=0)
    cancelled_orders: int = Field(ge=0)
    incident_orders: int = Field(ge=0)

    total_inventory_products: int = Field(ge=0)
    physical_stock: int = Field(ge=0)
    reserved_stock: int = Field(ge=0)
    available_stock: int = Field(ge=0)
    low_stock_products: int = Field(ge=0)

    total_risks: int = Field(ge=0)
    high_risks: int = Field(ge=0)
    medium_risks: int = Field(ge=0)

    forecast_products: int = Field(ge=0)
    forecast_7_days_units: float = Field(ge=0)

    products_to_replenish: int = Field(ge=0)
    total_replenishment_quantity: int = Field(ge=0)

    total_warehouses: int = Field(ge=0)

    overdue_orders: int = Field(ge=0)
    at_risk_orders: int = Field(ge=0)
    on_time_delivery_rate: float = Field(ge=0, le=100)


class MarketplaceDirectorMetrics(BaseModel):
    marketplace: Literal["OZON", "WB"]

    total_orders: int = Field(ge=0)
    active_orders: int = Field(ge=0)
    delivered_orders: int = Field(ge=0)

    inventory_products: int = Field(ge=0)
    available_stock: int = Field(ge=0)
    low_stock_products: int = Field(ge=0)

    forecast_7_days_units: float = Field(ge=0)
    products_to_replenish: int = Field(ge=0)

    overdue_orders: int = Field(ge=0)
    at_risk_orders: int = Field(ge=0)
    on_time_delivery_rate: float = Field(ge=0, le=100)


class DirectorAffectedOrder(BaseModel):
    order_id: str
    marketplace: Literal["OZON", "WB"]
    order_status: str
    sla_status: str | None = None
    delivery_deadline: datetime | None = None
    delay_hours: float | None = None
    hours_until_deadline: float | None = None
    issue_description: str | None = None


class DirectorAffectedProduct(BaseModel):
    marketplace: Literal["OZON", "WB"]
    sku: str
    warehouse_id: str | None = None

    physical_stock: int = Field(ge=0)
    reserved_stock: int = Field(ge=0)
    available_stock: int = Field(ge=0)
    safety_stock: int = Field(ge=0)

    average_daily_demand: Decimal | None = None
    lead_time_days: int | None = None
    review_period_days: int | None = None
    target_stock: Decimal | None = None
    replenishment_quantity: int = Field(default=0, ge=0)


class DirectorRecommendation(BaseModel):
    recommendation_id: str

    category: Literal[
        "INVENTORY",
        "DELIVERY",
        "ORDERS",
        "WAREHOUSE",
        "REPLENISHMENT",
        "RISK",
    ]

    priority: RecommendationPriority

    title: str
    description: str
    suggested_action: str

    marketplace: Literal["OZON", "WB"] | None = None

    affected_skus: list[str] = Field(default_factory=list)
    affected_orders: list[str] = Field(default_factory=list)

    affected_order_details: list[DirectorAffectedOrder] = Field(
        default_factory=list
    )
    affected_product_details: list[DirectorAffectedProduct] = Field(
        default_factory=list
    )

    management_steps: list[str] = Field(default_factory=list)
    expected_impact: str | None = None

    requires_approval: bool = True
    rationale: str


class AIDirectorOverview(BaseModel):
    generated_at: datetime

    overall_status: DirectorStatus
    executive_summary: str

    metrics: DirectorMetrics

    marketplaces: list[MarketplaceDirectorMetrics] = Field(
        default_factory=list
    )

    recommendations: list[DirectorRecommendation] = Field(
        default_factory=list
    )

    total_recommendations: int = Field(ge=0)
    high_priority_recommendations: int = Field(ge=0)
    medium_priority_recommendations: int = Field(ge=0)
    low_priority_recommendations: int = Field(ge=0)

    decision_mode: Literal["HUMAN_APPROVAL"] = "HUMAN_APPROVAL"
