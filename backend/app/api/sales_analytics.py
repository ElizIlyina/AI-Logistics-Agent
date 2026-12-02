
from datetime import date
from typing import Literal

from fastapi import APIRouter, HTTPException

from backend.app.services.sales_analytics_service import (
    SalesAnalyticsService
)


router = APIRouter()

analytics_service = SalesAnalyticsService()


@router.get("/overview")
def get_sales_overview(
    marketplace: Literal["OZON", "WB"] | None = None,
    date_from: date | None = None,
    date_to: date | None = None
):
    try:
        analytics = analytics_service.get_overview(
            marketplace=marketplace,
            date_from=date_from,
            date_to=date_to
        )
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

    return {
        "success": True,
        "marketplace": marketplace or "ALL",
        "date_from": date_from,
        "date_to": date_to,
        "analytics": analytics
    }
