
from fastapi import APIRouter

from backend.app.schemas.warehouse import WarehouseOverview
from backend.app.services.warehouse_service import WarehouseService


router = APIRouter()


@router.get("/overview", response_model=WarehouseOverview)
def get_warehouse_overview():
    service = WarehouseService()
    return service.generate_overview()
