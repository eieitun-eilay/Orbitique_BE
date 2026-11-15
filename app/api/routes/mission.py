from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from app.db.database import get_session
from app.schemas.mission import MissionCreate, MissionDetailResponse, GameConfigResponse
from app.services.mission_service import create_mission, get_mission_by_id
from app.core.config import GAME_CONFIG


router = APIRouter(
    prefix="/api/v1/missions",
    tags=["missions"]
)


@router.post("/", response_model=MissionDetailResponse, status_code=status.HTTP_201_CREATED)
def create_new_mission(
    mission_data: MissionCreate,
    session: Session = Depends(get_session)
):
    """
    Create a new mission with:
    - 1 Mission record
    - 1 Resource record
    - Initial Building records
    - Initial mission configuration
    """
    try:
        return create_mission(mission_data, session)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create mission: {str(e)}"
        )


@router.get("/config", response_model=GameConfigResponse)
def get_game_config():
    """
    Get the current game configuration
    """
    return GameConfigResponse(**GAME_CONFIG)
    
@router.get("/{mission_id}", response_model=MissionDetailResponse)
def get_mission(
    mission_id: int,
    session: Session = Depends(get_session)
):
    """
    Get mission information for frontend dashboard
    """
    mission = get_mission_by_id(mission_id, session)
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found"
        )
    return mission



