
from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from backend.app.services.assistant_service import AssistantService

import logging

logger = logging.getLogger(__name__)
router = APIRouter()


class AssistantChatRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="User message",
    )
    language: Literal["ru", "en", "ar"] = "en"


class AssistantChatResponse(BaseModel):
    answer: str
    model: str
    language: Literal["ru", "en", "ar"]


@lru_cache(maxsize=1)
def get_assistant_service() -> AssistantService:
    """Create one reusable assistant service instance."""
    return AssistantService()


def generate_answer(message: str, language: str) -> tuple[str, str]:
    service = get_assistant_service()
    answer = service.chat(
        message=message,
        language=language,
    )
    return answer, service.model


@router.post(
    "/chat",
    response_model=AssistantChatResponse,
    summary="Chat with AI Logistics Assistant",
)
async def chat_with_assistant(
    request: AssistantChatRequest,
) -> AssistantChatResponse:
    try:
        answer, model = await run_in_threadpool(
            generate_answer,
            request.message,
            request.language,
        )

        return AssistantChatResponse(
            answer=answer,
            model=model,
            language=request.language,
        )

    except RuntimeError as exc:
        logger.exception("Assistant configuration error: %s", exc)

        if "GEMINI_API_KEY" in str(exc):
            raise HTTPException(
                status_code=503,
                detail="AI model API key is not configured.",
            ) from exc

        raise HTTPException(
            status_code=502,
            detail="The AI assistant could not generate a response.",
        ) from exc

    except Exception as exc:
        logger.exception("AI Assistant error: %s", exc)

        raise HTTPException(
            status_code=502,
            detail="The AI assistant service is temporarily unavailable.",
        ) from exc