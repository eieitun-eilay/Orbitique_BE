from typing import Optional, Any, List
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import JSON, Column

from app.models.greenhouse import GreenhouseCrop


class Building(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    mission_id: int = Field(
        foreign_key="mission.id",
        index=True
    )
    building_type: str
    level: int = Field(default=1)
    quantity: int = Field(default=1)
    status: str = Field(default="operational")
    condition: float = Field(default=100.0, ge=0.0, le=100.0)  # 0–100%
    operational_status: str = Field(default="operational")
    daily_production: dict = Field(default_factory=dict, sa_column=Column(JSON))  # e.g., {"water": -15.0, "energy": 20.0}
    
    # Relationship
    mission: Optional["Mission"] = Relationship(
        back_populates="buildings"
    )
    greenhouse_crops: List["GreenhouseCrop"] = Relationship(
        back_populates="building"
    )
