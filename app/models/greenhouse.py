from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime


class GreenhouseCrop(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    mission_id: int = Field(
        foreign_key="mission.id",
        index=True
    )
    building_id: int = Field(
        foreign_key="building.id",
        index=True
    )
    crop_type: str  # "lettuce" or "potato"
    planted_at_day: int  # Day when crop was planted
    growth_days: int  # Total days needed to grow (2 for lettuce, 3 for potato)
    status: str = Field(default="growing")  # "growing", "ready_to_harvest", "harvested"
    harvested_at_day: Optional[int] = None
    
    # Relationships
    mission: Optional["Mission"] = Relationship(
        back_populates="greenhouse_crops"
    )
    building: Optional["Building"] = Relationship(
        back_populates="greenhouse_crops"
    )
