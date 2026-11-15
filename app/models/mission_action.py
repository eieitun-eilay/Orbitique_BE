from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import JSON, Column
from datetime import datetime, timezone


class MissionAction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    mission_id: int = Field(
        foreign_key="mission.id",
        index=True
    )
    action_type: str  # "build", "upgrade", "repair", "purchase", "event_decision"
    target: str  # e.g., "Water Recycler", "event_solar_storm"
    details: str = Field(default="")
    cost: dict = Field(default_factory=dict, sa_column=Column(JSON))  # {"water": 10.0, "build_credits": 50.0}
    result: str = Field(default="success")  # "success", "insufficient_resources", "invalid_action"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    
    # Relationship
    mission: Optional["Mission"] = Relationship(
        back_populates="actions"
    )
