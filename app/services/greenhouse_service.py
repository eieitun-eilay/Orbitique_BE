from typing import Optional, List, Dict, Any
from sqlmodel import Session, select, func
from app.models import Mission, Resource, Building, GreenhouseCrop, MissionAction
from app.schemas.greenhouse import (
    GreenhouseCropCreate,
    GreenhouseCropResponse,
    PlantCropRequest,
    PlantCropResponse,
    HarvestCropResponse,
    GreenhouseStatus
)
from app.core.config import GAME_CONFIG


def get_greenhouse_status(
    mission_id: int,
    building_id: int,
    session: Session
) -> GreenhouseStatus:
    """
    Get the current status of the greenhouse for a specific building.
    """
    # Get the building
    building = session.exec(
        select(Building).where(
            Building.id == building_id,
            Building.mission_id == mission_id
        )
    ).first()
    
    if not building:
        return GreenhouseStatus(status="empty")
    
    # Get any existing crop for this building
    crop = session.exec(
        select(GreenhouseCrop).where(
            GreenhouseCrop.building_id == building_id,
            GreenhouseCrop.mission_id == mission_id,
            GreenhouseCrop.status.in_(["growing", "ready_to_harvest"])
        )
    ).first()
    
    if not crop:
        return GreenhouseStatus(status="empty")
    
    # Get mission to determine current day
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()
    
    if not mission:
        return GreenhouseStatus(status="empty")
    
    # Calculate growth progress
    current_day = mission.current_day
    growth_progress = current_day - crop.planted_at_day
    
    # Determine status
    if crop.status == "ready_to_harvest":
        status = "ready_to_harvest"
    elif growth_progress >= crop.growth_days:
        status = "ready_to_harvest"
    else:
        status = "growing"
    
    # Get crop configuration
    crop_config = {
        "lettuce": {
            "growth_days": 2,
            "required_water": 10.0,
            "required_energy": 5.0,
            "harvest_food": 30.0,
            "harvest_score": 20
        },
        "potato": {
            "growth_days": 3,
            "required_water": 15.0,
            "required_energy": 8.0,
            "harvest_food": 45.0,
            "harvest_score": 30
        }
    }
    
    config = crop_config.get(crop.crop_type, crop_config["lettuce"])
    
    return GreenhouseStatus(
        crop_type=crop.crop_type,
        status=status,
        growth_progress=growth_progress,
        total_growth_days=config["growth_days"],
        expected_harvest_day=crop.planted_at_day + config["growth_days"],
        harvest_food=config["harvest_food"],
        harvest_score=config["harvest_score"],
        required_water=config["required_water"],
        required_energy=config["required_energy"]
    )


def plant_crop(
    mission_id: int,
    building_id: int,
    plant_request: PlantCropRequest,
    session: Session
) -> PlantCropResponse:
    """
    Plant a crop in the greenhouse.
    """
    # Validate crop type
    if plant_request.crop_type not in ["lettuce", "potato"]:
        return PlantCropResponse(
            success=False,
            message="Invalid crop type. Choose 'lettuce' or 'potato'",
            updated_resources={},
            greenhouse_status=GreenhouseStatus(status="empty")
        )
    
    # Get mission
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()
    
    if not mission:
        return PlantCropResponse(
            success=False,
            message="Mission not found",
            updated_resources={},
            greenhouse_status=GreenhouseStatus(status="empty")
        )
    
    # Get building
    building = session.exec(
        select(Building).where(
            Building.id == building_id,
            Building.mission_id == mission_id
        )
    ).first()
    
    if not building:
        return PlantCropResponse(
            success=False,
            message="Building not found",
            updated_resources={},
            greenhouse_status=GreenhouseStatus(status="empty")
        )
    
    # Check if there's already a growing crop
    existing_crop = session.exec(
        select(GreenhouseCrop).where(
            GreenhouseCrop.building_id == building_id,
            GreenhouseCrop.mission_id == mission_id,
            GreenhouseCrop.status.in_(["growing", "ready_to_harvest"])
        )
    ).first()
    
    if existing_crop:
        return PlantCropResponse(
            success=False,
            message="Greenhouse is already occupied with a growing crop",
            updated_resources={},
            greenhouse_status=get_greenhouse_status(mission_id, building_id, session)
        )
    
    # Get resources
    resource = session.exec(
        select(Resource).where(Resource.mission_id == mission_id)
    ).first()
    
    if not resource:
        return PlantCropResponse(
            success=False,
            message="Resource record not found",
            updated_resources={},
            greenhouse_status=GreenhouseStatus(status="empty")
        )
    
    # Get crop configuration
    crop_config = {
        "lettuce": {
            "growth_days": 2,
            "required_water": 10.0,
            "required_energy": 5.0,
            "harvest_food": 30.0,
            "harvest_score": 20
        },
        "potato": {
            "growth_days": 3,
            "required_water": 15.0,
            "required_energy": 8.0,
            "harvest_food": 45.0,
            "harvest_score": 30
        }
    }
    
    config = crop_config.get(plant_request.crop_type)
    
    # Check resources
    insufficient_resources = []
    
    if resource.water < config["required_water"]:
        insufficient_resources.append(f"water: need {config['required_water']}, have {resource.water}")
    
    if resource.energy < config["required_energy"]:
        insufficient_resources.append(f"energy: need {config['required_energy']}, have {resource.energy}")
    
    if insufficient_resources:
        return PlantCropResponse(
            success=False,
            message="Insufficient resources for planting",
            updated_resources={
                "water": resource.water,
                "oxygen": resource.oxygen,
                "food": resource.food,
                "energy": resource.energy,
                "build_credits": resource.build_credits
            },
            greenhouse_status=GreenhouseStatus(status="empty")
        )
    
    # Deduct resources
    resource.water -= config["required_water"]
    resource.energy -= config["required_energy"]
    
    # Create new crop
    crop = GreenhouseCrop(
        mission_id=mission_id,
        building_id=building_id,
        crop_type=plant_request.crop_type,
        planted_at_day=mission.current_day,
        growth_days=config["growth_days"],
        status="growing"
    )
    
    session.add(crop)
    session.flush()
    
    # Record action
    action = MissionAction(
        mission_id=mission_id,
        action_type="greenhouse_plant",
        target=f"{plant_request.crop_type}",
        details=f"Planted {plant_request.crop_type} in greenhouse",
        cost={
            "water": config["required_water"],
            "energy": config["required_energy"]
        },
        result="success"
    )
    
    session.add(action)
    
    # Save changes
    session.commit()
    session.refresh(resource)
    session.refresh(crop)
    
    return PlantCropResponse(
        success=True,
        message=f"Successfully planted {plant_request.crop_type}",
        updated_resources={
            "water": resource.water,
            "oxygen": resource.oxygen,
            "food": resource.food,
            "energy": resource.energy,
            "build_credits": resource.build_credits
        },
        greenhouse_status=get_greenhouse_status(mission_id, building_id, session)
    )


def harvest_crop(
    mission_id: int,
    building_id: int,
    session: Session
) -> HarvestCropResponse:
    """
    Harvest a ready crop from the greenhouse.
    """
    # Get mission
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()
    
    if not mission:
        return HarvestCropResponse(
            success=False,
            message="Mission not found",
            updated_resources={},
            greenhouse_status=GreenhouseStatus(status="empty"),
            food_added=0.0,
            score_added=0
        )
    
    # Get building
    building = session.exec(
        select(Building).where(
            Building.id == building_id,
            Building.mission_id == mission_id
        )
    ).first()
    
    if not building:
        return HarvestCropResponse(
            success=False,
            message="Building not found",
            updated_resources={},
            greenhouse_status=GreenhouseStatus(status="empty"),
            food_added=0.0,
            score_added=0
        )
    
    # Get ready crop
    crop = session.exec(
        select(GreenhouseCrop).where(
            GreenhouseCrop.building_id == building_id,
            GreenhouseCrop.mission_id == mission_id,
            GreenhouseCrop.status == "ready_to_harvest"
        )
    ).first()
    
    if not crop:
        return HarvestCropResponse(
            success=False,
            message="No crop ready to harvest",
            updated_resources={},
            greenhouse_status=get_greenhouse_status(mission_id, building_id, session),
            food_added=0.0,
            score_added=0
        )
    
    # Get resources
    resource = session.exec(
        select(Resource).where(Resource.mission_id == mission_id)
    ).first()
    
    if not resource:
        return HarvestCropResponse(
            success=False,
            message="Resource record not found",
            updated_resources={},
            greenhouse_status=GreenhouseStatus(status="empty"),
            food_added=0.0,
            score_added=0
        )
    
    # Get crop configuration
    crop_config = {
        "lettuce": {
            "harvest_food": 30.0,
            "harvest_score": 20
        },
        "potato": {
            "harvest_food": 45.0,
            "harvest_score": 30
        }
    }
    
    config = crop_config.get(crop.crop_type)
    
    # Add resources
    resource.food += config["harvest_food"]
    # Note: Score is stored in mission actions or would need a separate field in Resource model
    
    # Update crop status
    crop.status = "harvested"
    crop.harvested_at_day = mission.current_day
    
    # Record action
    action = MissionAction(
        mission_id=mission_id,
        action_type="greenhouse_harvest",
        target=f"{crop.crop_type}",
        details=f"Harvested {crop.crop_type} from greenhouse",
        cost={},
        result="success"
    )
    
    session.add(action)
    
    # Save changes
    session.commit()
    session.refresh(resource)
    session.refresh(crop)
    
    return HarvestCropResponse(
        success=True,
        message=f"Successfully harvested {crop.crop_type}",
        updated_resources={
            "water": resource.water,
            "oxygen": resource.oxygen,
            "food": resource.food,
            "energy": resource.energy,
            "build_credits": resource.build_credits
        },
        greenhouse_status=GreenhouseStatus(status="empty"),
        food_added=config["harvest_food"],
        score_added=config["harvest_score"]
    )


def update_greenhouse_growth(
    mission_id: int,
    session: Session
) -> None:
    """
    Update greenhouse crop growth when advancing to next day.
    Called from daily simulation service.
    """
    # Get all growing crops for this mission
    crops = session.exec(
        select(GreenhouseCrop).where(
            GreenhouseCrop.mission_id == mission_id,
            GreenhouseCrop.status == "growing"
        )
    ).all()
    
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()
    
    if not mission:
        return
    
    # Update each crop's status based on current day
    for crop in crops:
        # Get crop configuration
        crop_config = {
            "lettuce": {"growth_days": 2},
            "potato": {"growth_days": 3}
        }
        
        config = crop_config.get(crop.crop_type, crop_config["lettuce"])
        
        # Check if crop is ready to harvest
        if mission.current_day - crop.planted_at_day >= config["growth_days"]:
            crop.status = "ready_to_harvest"
    
    session.commit()
