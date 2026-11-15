from pydantic import BaseModel
from typing import Dict, Any


class EventDecisionRequest(BaseModel):
    event_id: str
    decision_id: str


class EventDecisionResponse(BaseModel):
    success: bool
    message: str
    updated_resources: Dict[str, float]
    event_resolution: str
