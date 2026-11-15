from typing import Optional
from sqlmodel import SQLModel, Field, Relationship


class Resource(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    mission_id: int = Field(
        foreign_key="mission.id",
        unique=True,
        index=True
    )
    water: float = Field(default=300.0)
    oxygen: float = Field(default=90.0)
    food: float = Field(default=90.0)
    energy: float = Field(default=180.0)
    build_credits: float = Field(default=100.0)
    
    # Relationship
    mission: Optional["Mission"] = Relationship(
        back_populates="resource"
    )
