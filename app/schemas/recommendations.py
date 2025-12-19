from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class SunExposure(str, Enum):
    full_sun = "full_sun"
    partial_shade = "partial_shade"
    shade = "shade"


class SoilType(str, Enum):
    clay = "clay"
    sandy = "sandy"
    loam = "loam"
    well_drained = "well_drained"
    organic = "organic"


class WaterPreference(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class MaintenanceLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class WindExposure(str, Enum):
    exposed = "exposed"
    sheltered = "sheltered"


class RecommendationRequest(BaseModel):
    city: str = Field(..., description="City name, e.g. Izmir")
    country: str = Field(..., description="Country name, e.g. Turkey")
    sun_exposure: SunExposure
    soil_type: SoilType
    watering_preference: WaterPreference
    maintenance_preference: MaintenanceLevel
    wind_exposure: WindExposure


class PlantScoreBreakdown(BaseModel):
    sun: int
    soil: int
    water: int
    maintenance: int
    wind: int
    climate: int


class PlantRecommendation(BaseModel):
    plant_id: int
    name_tr: str
    name_latin: str
    suitability_status: str
    total_score: int
    cost_level: str
    maintenance_summary: str
    breakdown: PlantScoreBreakdown


class RecommendationResponse(BaseModel):
    results: List[PlantRecommendation]


class AIRecommendationRequest(RecommendationRequest):
    top_n: int = Field(5, ge=1, le=20, description="How many top plants to send to the AI")
    language: str = Field("tr", description="Language for the AI explanation, e.g. 'tr' or 'en'")


class AIChosenPlant(BaseModel):
    plant_id: int
    reasoning: str
    source: str = "ai"


class AIRecommendationResponse(BaseModel):
    rule_based_results: List[PlantRecommendation]
    ai_best: Optional[AIChosenPlant]
