
from fastapi import APIRouter

from backend.app.schemas.risk import RiskSummary
from backend.app.services.risk_detection_service import (
    RiskDetectionService
)


router = APIRouter()

risk_service = RiskDetectionService()


@router.get("/overview", response_model=RiskSummary)
def get_risk_overview():
    return risk_service.get_risk_summary()
