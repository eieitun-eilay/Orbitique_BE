from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from app.db.database import get_session
from app.models import Mission, Building
from app.schemas.greenhouse import (
    PlantCropRequest,
    PlantCropResponse,
    HarvestCropResponse,
    GreenhouseDetailResponse
)
from app.services.greenhouse_service import (
    plant_crop,
    harvest_crop,
    get_greenhouse_status
)
from app.services.building_service import get_building_detail
from app.schemas.building import BuildingDetailResponse

router = APIRouter(
    prefix="/api/v1/missions",
    tags=["greenhouse"]
)


@router.post("/{mission_id}/buildings/{building_id}/greenhouse/plant")
def plant_greenhouse_crop(
    mission_id: int,
    building_id: int,
    plant_request: PlantCropRequest,
    session: Session = Depends(get_session)
) -> PlantCropResponse:
    """
    Plant a crop in the greenhouse.
    """
    return plant_crop(mission_id, building_id, plant_request, session)


@router.post("/{mission_id}/buildings/{building_id}/greenhouse/harvest")
def harvest_greenhouse_crop(
    mission_id: int,
    building_id: int,
    session: Session = Depends(get_session)
) -> HarvestCropResponse:
    """
    Harvest a ready crop from the greenhouse.
    """
    return harvest_crop(mission_id, building_id, session)


@router.get("/{mission_id}/buildings/{building_id}/greenhouse/status")
def get_greenhouse_status_endpoint(
    mission_id: int,
    building_id: int,
    session: Session = Depends(get_session)
) -> GreenhouseDetailResponse:
    """
    Get detailed greenhouse status including building info and crop status.
    """
    # Get building detail
    building_detail = get_building_detail(mission_id, building_id, session)
    
    if not building_detail:
        raise HTTPException(status_code=404, detail="Building not found")
    
    # Get greenhouse status
    greenhouse_status = get_greenhouse_status(mission_id, building_id, session)
    
    # Determine available actions
    available_actions = []
    if greenhouse_status.status == "empty":
        available_actions = ["plant"]
    elif greenhouse_status.status == "growing":
        available_actions = []
    elif greenhouse_status.status == "ready_to_harvest":
        available_actions = ["harvest"]
    
    return GreenhouseDetailResponse(
        id=building_detail.id,
        building_type=building_detail.building_type,
        level=building_detail.level,
        quantity=building_detail.quantity,
        status=building_detail.status,
        greenhouse_status=greenhouse_status,
        available_actions=available_actions
    )
