from pydantic import BaseModel, Field
from typing import Dict, Any, Optional


class ResourceSummary(BaseModel):
    water: float
    oxygen: float
    food: float
    energy: float
    build_credits: float
    current_day: int
    mission_status: str
    days_remaining: int
    base_name: str
    base_condition: float
    base_capacity: int


class PurchaseRequest(BaseModel):
    resource_type: str  # e.g., "water", "oxygen", "food", "energy", "build_credits"
    quantity: float = Field(gt=0)


class PurchaseResponse(BaseModel):
    success: bool
    message: str
    updated_resources: Dict[str, float]
