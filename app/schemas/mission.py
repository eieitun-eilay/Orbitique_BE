from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from enum import Enum
from app.schemas.building import BuildingResponse


class GameMode(str, Enum):
    GUIDED = "guided"
    CUSTOM = "custom"


class Difficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class MissionCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    game_mode: GameMode
    difficulty: Difficulty = Difficulty.BEGINNER
    total_days: int = Field(default=30, gt=0)
    crew_count: int = Field(default=3, ge=1, le=6)
    # Custom mode parameters
    starting_water: Optional[float] = None
    starting_oxygen: Optional[float] = None
    starting_food: Optional[float] = None
    starting_energy: Optional[float] = None
    starting_credits: Optional[float] = None


class MissionResponse(BaseModel):
    id: int
    name: str
    game_mode: str
    difficulty: str
    current_day: int
    total_days: int
    crew_count: int
    status: str


class MissionWithResources(MissionResponse):
    water: float
    oxygen: float
    food: float
    energy: float
    build_credits: float


class MissionDetailResponse(MissionWithResources):
    buildings: List["BuildingResponse"]  # forward ref
    daily_logs: List["DailyLogResponse"]
    base: Optional["BaseResponse"] = None


class BuildRequest(BaseModel):
    building_type: str
    level: int = Field(default=1)


class BuildResponse(BaseModel):
    success: bool
    message: str
    updated_resources: Dict[str, float]
    new_building_id: Optional[int] = None


class AdvanceDayResponse(BaseModel):
    success: bool
    message: str
    day: int
    resources: Dict[str, float]
    net_changes: Dict[str, float]
    event: Optional[Dict[str, Any]] = None
    daily_log: "DailyLogResponse"


class DailyLogResponse(BaseModel):
    id: int
    day: int
    water_change: float
    oxygen_change: float
    food_change: float
    energy_change: float
    build_credits_change: float = Field(default=0.0)
    event_description: Optional[str] = None
    created_at: Optional[str] = None


class BaseResponse(BaseModel):
    id: int
    name: str
    condition: float
    capacity: int
    maintenance_status: str
    created_at: Optional[str] = None


class GameConfigResponse(BaseModel):
    default_mission_duration: int
    default_crew_count: int
    default_mission_name: str
    starting_resources: Dict[str, float]
    max_resources: Dict[str, float]
    base_daily_consumption: Dict[str, float]
    resource_consumption_per_crew: Dict[str, float]
    building_costs: Dict[str, float]
    events: Dict[str, Any]

MissionDetailResponse.model_rebuild()
AdvanceDayResponse.model_rebuild()