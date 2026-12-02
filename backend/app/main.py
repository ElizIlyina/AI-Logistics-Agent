
from datetime import datetime, timezone

from fastapi import FastAPI
from backend.app.api import assistant
from backend.app.api.orders import router as orders_router
from backend.app.api.inventory import router as inventory_router
from backend.app.api.sales_analytics import router as analytics_router
from backend.app.api.risk_detection import router as risk_router
from backend.app.api.forecast import router as forecast_router
from backend.app.api.replenishment import router as replenishment_router
from backend.app.api.warehouse import router as warehouse_router
from backend.app.api.delivery import router as delivery_router
from backend.app.api.ai_director import router as ai_director_router


app = FastAPI(
    title="AI Logistics Agent",
    description="Logistics management system for Ozon and Wildberries",
    version="0.1.0"
)

app.include_router(
    orders_router,
    prefix="/api/v1",
    tags=["Orders"]
)

app.include_router(
    inventory_router,
    prefix="/api/v1/inventory",
    tags=["Inventory"]
)

app.include_router(
    analytics_router,
    prefix="/api/v1/analytics",
    tags=["Sales Analytics"]
)

app.include_router(
    risk_router,
    prefix="/api/v1/risks",
    tags=["Risk Detection"]
)

app.include_router(
    forecast_router,
    prefix="/api/v1/forecast",
    tags=["Demand Forecasting"]
)

app.include_router(
    replenishment_router,
    prefix="/api/v1/replenishment",
    tags=["Replenishment"]
)

app.include_router(
    warehouse_router,
    prefix="/api/v1/warehouses",
    tags=["Warehouse Management"]
)

app.include_router(
    delivery_router,
    prefix="/api/v1/delivery",
    tags=["Delivery & SLA"]
)

app.include_router(
    ai_director_router,
    prefix="/api/v1/ai-director",
    tags=["AI Logistics Director"]
)


@app.get("/")
def root():
    return {
        "message": "AI Logistics Agent is running",
        "version": "0.1.0"
    }


@app.get("/api/v1/health")
def health_check():
    return {
        "success": True,
        "service": "AI Logistics Agent",
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

app.include_router(
    assistant.router,
    prefix="/api/v1/assistant",
    tags=["Assistant"],
)