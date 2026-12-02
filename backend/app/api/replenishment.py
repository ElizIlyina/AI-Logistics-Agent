
from fastapi import APIRouter

from backend.app.schemas.replenishment import ReplenishmentOverview
from backend.app.services.replenishment_service import ReplenishmentService


router = APIRouter()


@router.get("/overview", response_model=ReplenishmentOverview)
def get_replenishment_overview():
    service = ReplenishmentService()
    return service.generate_recommendations()
