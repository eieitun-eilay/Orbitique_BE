from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class BuildingResponse(BaseModel):
    id: int
    building_type: str
    level: int
    quantity: int
    status: str


class BuildingStatus(BaseModel):
    building_type: str
    level: int
    quantity: int
    status: str
    production: Dict[str, float]


class BuildingDetailResponse(BaseModel):
    id: int
    building_type: str
    level: int
    quantity: int
    status: str
    condition: float
    operational_status: str
    daily_production: Dict[str, float]
    upgrade_cost: Optional[Dict[str, float]] = None
    repair_cost: Optional[Dict[str, float]] = None
    available_actions: List[str]
    effect_description: str


class UpgradeRequest(BaseModel):
    building_id: int
    level: int = Field(default=2, gt=1)


class RepairRequest(BaseModel):
    building_id: int
