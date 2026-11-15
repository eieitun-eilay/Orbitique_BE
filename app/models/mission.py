from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone

from app.models.greenhouse import GreenhouseCrop


class Mission(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    game_mode: str
    difficulty: str = Field(default="beginner")
    current_day: int = Field(default=1)
    total_days: int
    crew_count: int = Field(default=1)
    status: str = Field(default="active")
    
    # Relationships
    resource: Optional["Resource"] = Relationship(
        back_populates="mission",
        sa_relationship_kwargs={"uselist": False}
    )
    buildings: List["Building"] = Relationship(
        back_populates="mission"
    )
    daily_logs: List["DailyLog"] = Relationship(
        back_populates="mission"
    )
    base: Optional["Base"] = Relationship(
        back_populates="mission",
        sa_relationship_kwargs={"uselist": False}
    )
    actions: List["MissionAction"] = Relationship(
        back_populates="mission"
    )
    greenhouse_crops: List["GreenhouseCrop"] = Relationship(
        back_populates="mission"
    )
