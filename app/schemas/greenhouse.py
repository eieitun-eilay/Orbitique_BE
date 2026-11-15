from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class GreenhouseCropBase(BaseModel):
    crop_type: str = Field(..., description="Type of crop: 'lettuce' or 'potato'")
    planted_at_day: int = Field(..., description="Day when crop was planted")
    growth_days: int = Field(..., description="Total days needed to grow")
    status: str = Field(default="growing", description="Crop status: 'growing', 'ready_to_harvest', 'harvested'")
    harvested_at_day: Optional[int] = Field(default=None, description="Day when crop was harvested")


class GreenhouseCropCreate(GreenhouseCropBase):
    mission_id: int
    building_id: int


class GreenhouseCropResponse(GreenhouseCropBase):
    id: int
    mission_id: int
    building_id: int


class GreenhouseStatus(BaseModel):
    crop_type: Optional[str] = None
    status: str = Field(default="empty", description="'empty', 'growing', 'ready_to_harvest'")
    growth_progress: int = Field(default=0, description="Current day of growth")
    total_growth_days: int = Field(default=0, description="Total days needed for growth")
    expected_harvest_day: Optional[int] = None
    harvest_food: float = Field(default=0.0, description="Food reward from harvest")
    harvest_score: int = Field(default=0, description="Score reward from harvest")
    required_water: float = Field(default=0.0, description="Water required for planting")
    required_energy: float = Field(default=0.0, description="Energy required for planting")


class PlantCropRequest(BaseModel):
    crop_type: str = Field(..., description="Type of crop to plant: 'lettuce' or 'potato'")


class PlantCropResponse(BaseModel):
    success: bool
    message: str
    updated_resources: Dict[str, float]
    greenhouse_status: GreenhouseStatus


class HarvestCropResponse(BaseModel):
    success: bool
    message: str
    updated_resources: Dict[str, float]
    greenhouse_status: GreenhouseStatus
    food_added: float
    score_added: int


class GreenhouseDetailResponse(BaseModel):
    id: int
    building_type: str
    level: int
    quantity: int
    status: str
    greenhouse_status: GreenhouseStatus
    available_actions: List[str]
