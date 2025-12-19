from fastapi import APIRouter

from ...schemas.recommendations import (
    AIRecommendationRequest,
    AIRecommendationResponse,
    RecommendationRequest,
    RecommendationResponse,
)
from ...services.scoring import get_ai_recommendation, get_recommendations

router = APIRouter()


@router.post("/recommendations", response_model=RecommendationResponse)
async def recommend_plants(payload: RecommendationRequest) -> RecommendationResponse:
    """Return a list of plants scored for suitability based on user inputs.

    For now this uses an in-memory rule set; later it can be backed by PostgreSQL.
    """
    results = await get_recommendations(payload)
    return RecommendationResponse(results=results)


@router.post("/ai-recommendation", response_model=AIRecommendationResponse)
async def ai_recommend_plants(payload: AIRecommendationRequest) -> AIRecommendationResponse:
    """Return rule-based results plus an AI-chosen best plant with reasoning."""
    return await get_ai_recommendation(payload)
