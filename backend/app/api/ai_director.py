
from fastapi import APIRouter
from fastapi import HTTPException

from backend.app.schemas.ai_director_decision import (
    DirectorDecision,
    DirectorDecisionCreate,
    DirectorDecisionList,
    DecisionAction,
)

from backend.app.services.ai_director_decision_repository import (
    AIDirectorDecisionRepository,
)

from backend.app.schemas.ai_director import AIDirectorOverview
from backend.app.services.ai_director_service import AIDirectorService


router = APIRouter()


@router.get(
    "/overview",
    response_model=AIDirectorOverview,
    summary="Get AI Logistics Director overview",
    description=(
        "Aggregates logistics metrics and generates "
        "management recommendations requiring human approval."
    ),
)
def get_ai_director_overview():
    service = AIDirectorService()
    return service.generate_overview()


decision_repository = AIDirectorDecisionRepository()


@router.get(
    "/decisions",
    response_model=DirectorDecisionList,
    summary="Get AI Director decisions",
)
def get_ai_director_decisions():
    decisions = decision_repository.get_all()

    return {
        "total": len(decisions),
        "decisions": decisions,
    }


def create_recommendation_decision(
    recommendation_id: str,
    action: DecisionAction,
    payload: DirectorDecisionCreate | None = None,
):
    service = AIDirectorService()
    overview = service.generate_overview()

    recommendation_ids = {
        recommendation.recommendation_id
        for recommendation in overview.recommendations
    }

    if recommendation_id not in recommendation_ids:
        raise HTTPException(
            status_code=404,
            detail=f"Recommendation '{recommendation_id}' not found",
        )

    try:
        return decision_repository.create(
            recommendation_id=recommendation_id,
            action=action.value,
            comment=payload.comment if payload else None,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@router.post(
    "/decisions/{recommendation_id}/approve",
    response_model=DirectorDecision,
    summary="Approve AI Director recommendation",
)
def approve_recommendation(
    recommendation_id: str,
    payload: DirectorDecisionCreate | None = None,
):
    return create_recommendation_decision(
        recommendation_id=recommendation_id,
        action=DecisionAction.APPROVED,
        payload=payload,
    )


@router.post(
    "/decisions/{recommendation_id}/reject",
    response_model=DirectorDecision,
    summary="Reject AI Director recommendation",
)
def reject_recommendation(
    recommendation_id: str,
    payload: DirectorDecisionCreate | None = None,
):
    return create_recommendation_decision(
        recommendation_id=recommendation_id,
        action=DecisionAction.REJECTED,
        payload=payload,
    )
