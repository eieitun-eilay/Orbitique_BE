from typing import Optional
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime, timezone


class DailyLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    mission_id: int = Field(
        foreign_key="mission.id",
        index=True
    )

    day: int

    # Daily resource changes
    water_change: float = Field(default=0.0)
    oxygen_change: float = Field(default=0.0)
    food_change: float = Field(default=0.0)
    energy_change: float = Field(default=0.0)
    build_credits_change: float = Field(default=0.0)

    # Event information
    event_description: Optional[str] = Field(default=None)

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    # Relationship
    mission: Optional["Mission"] = Relationship(
        back_populates="daily_logs"
    )