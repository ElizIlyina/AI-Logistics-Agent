
from fastapi import APIRouter

from backend.app.schemas.forecast import ForecastOverview
from backend.app.services.forecast_service import ForecastService


router = APIRouter()


@router.get(
    "/overview",
    response_model=ForecastOverview
)
def get_forecast_overview():
    service = ForecastService()

    return service.generate_forecast()
