from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from app.schemas.mission import MissionDetailResponse
from app.schemas.resource import ResourceSummary
from app.schemas.building import BuildingStatus


class MissionDashboardResponse(BaseModel):
    mission: MissionDetailResponse
    resources: ResourceSummary
    buildings: List[BuildingStatus]
    next_day_available: bool
    last_event: Optional[Dict[str, str]] = None
