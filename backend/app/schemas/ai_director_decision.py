
from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class DecisionAction(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class DirectorDecisionCreate(BaseModel):
    comment: str | None = Field(
        default=None,
        max_length=2000,
        description="Комментарий руководителя к решению",
    )


class DirectorDecision(BaseModel):
    recommendation_id: str
    action: DecisionAction
    comment: str | None = None
    decided_at: datetime
    decision_mode: str = "HUMAN_APPROVAL"


class DirectorDecisionList(BaseModel):
    total: int
    decisions: list[DirectorDecision] = Field(default_factory=list)
