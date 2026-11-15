from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlmodel import Session
from app.db.database import get_session
from app.schemas.mission import BuildRequest, BuildResponse
from app.schemas.building import UpgradeRequest, RepairRequest, BuildingResponse, BuildingDetailResponse
from app.services.building_service import build_structure, upgrade_building, repair_building, get_mission_buildings, get_building_detail


router = APIRouter(
    prefix="/api/v1/missions",
    tags=["buildings"]
)


@router.post("/{mission_id}/build", response_model=BuildResponse)
def build_mission_structure(
    mission_id: int,
    build_request: BuildRequest,
    session: Session = Depends(get_session)
):
    """
    Build or upgrade a structure in the mission
    """
    try:
        return build_structure(mission_id, build_request, session)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to build structure: {str(e)}"
        )


@router.patch("/{mission_id}/buildings/{building_id}", response_model=BuildResponse)
def upgrade_mission_building(
    mission_id: int,
    building_id: int,
    upgrade_request: UpgradeRequest,
    session: Session = Depends(get_session)
):
    """
    Upgrade an existing building
    """
    try:
        return upgrade_building(mission_id, building_id, upgrade_request, session)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upgrade building: {str(e)}"
        )


@router.post("/{mission_id}/buildings/{building_id}/repair", response_model=BuildResponse)
def repair_mission_building(
    mission_id: int,
    building_id: int,
    repair_request: RepairRequest = Body(...),
    session: Session = Depends(get_session)
):
    """
    Repair a damaged building
    """
    try:
        return repair_building(mission_id, building_id, session)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to repair building: {str(e)}"
        )


@router.get("/{mission_id}/buildings", response_model=list[BuildingResponse])
def get_mission_building_list(
    mission_id: int,
    session: Session = Depends(get_session)
):
    """
    Get list of all buildings for the mission
    """
    from app.services.building_service import get_mission_buildings
    
    buildings = get_mission_buildings(mission_id, session)
    if not buildings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No buildings found for mission {mission_id}"
        )
    return buildings


@router.get("/{mission_id}/buildings/{building_id}", response_model=BuildingDetailResponse)
def get_building_detail(
    mission_id: int,
    building_id: int,
    session: Session = Depends(get_session)
):
    """
    Get detailed information about a specific building
    """
    from app.services.building_service import get_building_detail
    
    try:
        building_detail = get_building_detail(mission_id, building_id, session)
        if not building_detail:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Building with id {building_id} not found for mission {mission_id}"
            )
        return building_detail
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get building detail: {str(e)}"
        )
