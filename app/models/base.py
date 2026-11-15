from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone


class Base(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    mission_id: int = Field(
        foreign_key="mission.id",
        unique=True,
        index=True
    )
    name: str = Field(default="Lunar Habitat Alpha")
    condition: float = Field(default=100.0, ge=0.0, le=100.0)  # 0–100%
    capacity: int = Field(default=6)  # max crew
    maintenance_status: str = Field(default="optimal")
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    
    # Relationship
    mission: Optional["Mission"] = Relationship(
        back_populates="base"
    )
