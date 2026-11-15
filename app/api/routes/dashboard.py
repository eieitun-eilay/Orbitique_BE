from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db.database import get_session
from app.schemas.dashboard import MissionDashboardResponse
from app.schemas.mission import BaseResponse
from app.services.dashboard_service import (
    get_mission_dashboard as fetch_mission_dashboard,
    get_mission_base as fetch_mission_base
)
from app.models import DailyLog


router = APIRouter(
    prefix="/api/v1/missions",
    tags=["dashboard"]
)


@router.get("/{mission_id}/dashboard", response_model=MissionDashboardResponse)
def get_mission_dashboard(mission_id: int, session: Session = Depends(get_session)):
    dashboard = fetch_mission_dashboard(mission_id, session)

    if not dashboard:
        raise HTTPException(
            status_code=404,
            detail=f"Mission dashboard for id {mission_id} not found"
        )

    return dashboard


@router.get("/{mission_id}/base", response_model=BaseResponse)
def get_mission_base(
    mission_id: int,
    session: Session = Depends(get_session)
):
    """
    Get base overview for the mission
    """
    base = fetch_mission_base(mission_id, session)

    if not base:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Base for mission {mission_id} not found"
        )

    return base


@router.get("/{mission_id}/logs")
def get_mission_logs(
    mission_id: int,
    session: Session = Depends(get_session)
):
    """
    Get mission daily logs
    """
    logs = session.exec(
        select(DailyLog)
        .where(DailyLog.mission_id == mission_id)
        .order_by(DailyLog.day)
    ).all()

    return {
        "logs": [
            {
                "id": log.id,
                "day": log.day,
                "water_change": log.water_change,
                "oxygen_change": log.oxygen_change,
                "food_change": log.food_change,
                "energy_change": log.energy_change,
                "build_credits_change": log.build_credits_change,
                "event_description": log.event_description,
                "created_at": log.created_at.isoformat() if log.created_at else None
            }
            for log in logs
        ]
    }