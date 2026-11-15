from sqlmodel import Session, select
from app.db.database import get_session
from app.models import Mission, Resource, Building, DailyLog
from app.schemas.mission import AdvanceDayResponse, DailyLogResponse
from app.core.config import GAME_CONFIG
from app.services.resource_service import calculate_daily_consumption, calculate_building_production, calculate_net_changes, update_resources
from app.services.event_service import apply_event_effects
from app.services.greenhouse_service import update_greenhouse_growth
from typing import List, Dict, Any, Tuple, Union
import random


def advance_day(mission_id: int, session: Session) -> AdvanceDayResponse:
    """Calculate next day's resources and create daily log"""
    # Get mission and resources
    mission = session.exec(select(Mission).where(Mission.id == mission_id)).first()
    if not mission:
        return AdvanceDayResponse(
            success=False, 
            message="Mission not found", 
            day=0, 
            resources={}, 
            net_changes={}, 
            daily_log=DailyLogResponse(
                id=0, day=0, water_change=0.0, oxygen_change=0.0, 
                food_change=0.0, energy_change=0.0, build_credits_change=0.0
            )
        )
    
    resource = session.exec(select(Resource).where(Resource.mission_id == mission_id)).first()
    if not resource:
        return AdvanceDayResponse(
            success=False, 
            message="Resource record not found", 
            day=0, 
            resources={}, 
            net_changes={}, 
            daily_log=DailyLogResponse(
                id=0, day=0, water_change=0.0, oxygen_change=0.0, 
                food_change=0.0, energy_change=0.0, build_credits_change=0.0
            )
        )
    
    # Get all buildings for this mission
    buildings = session.exec(select(Building).where(Building.mission_id == mission_id)).all()
    
    # Calculate daily consumption
    consumption = calculate_daily_consumption(mission.crew_count)
    
    # Calculate building production
    production = calculate_building_production(buildings, mission.crew_count)
    
    # Determine if an event should occur
    event_name = None
    event_probability = 0.0
    
    # Random event selection based on probabilities
    random_value = random.random()
    cumulative_probability = 0.0
    
    for event, config in GAME_CONFIG["events"].items():
        cumulative_probability += config.get("probability", 0.0)
        if random_value <= cumulative_probability:
            event_name = event
            break
    
    # Apply event effects
    event_effects = {}
    if event_name:
        # Apply event effects
        resource_dict = {
            "water": resource.water,
            "oxygen": resource.oxygen,
            "food": resource.food,
            "energy": resource.energy,
            "build_credits": resource.build_credits
        }
        
        # For now, just apply simple effects
        event_config = GAME_CONFIG["events"][event_name]
        effects = event_config.get("effects", {})
        
        for effect_type, effect_value in effects.items():
            if effect_type in resource_dict:
                resource_dict[effect_type] += effect_value
        
        # Update resource object
        resource.water = resource_dict["water"]
        resource.oxygen = resource_dict["oxygen"]
        resource.food = resource_dict["food"]
        resource.energy = resource_dict["energy"]
        resource.build_credits = resource_dict["build_credits"]
        
        event_effects = {"name": event_name, "description": event_config.get("description", "")}
    
    # Calculate net changes
    net_changes = calculate_net_changes(consumption, production, {
        "water": resource.water,
        "oxygen": resource.oxygen,
        "food": resource.food,
        "energy": resource.energy
    }, event_effects)
    
    # Update resources with net changes
    updated_resources = update_resources({
        "water": resource.water,
        "oxygen": resource.oxygen,
        "food": resource.food,
        "energy": resource.energy,
        "build_credits": resource.build_credits
    }, net_changes, GAME_CONFIG["max_resources"])
    
    # Update resource record
    resource.water = updated_resources["water"]
    resource.oxygen = updated_resources["oxygen"]
    resource.food = updated_resources["food"]
    resource.energy = updated_resources["energy"]
    resource.build_credits = updated_resources["build_credits"]
    
    # Increment mission day
    mission.current_day += 1
        
    # Update greenhouse crop growth
    update_greenhouse_growth(mission_id, session)
        
    # Create daily log
    daily_log = DailyLog(
        mission_id=mission_id,
        day=mission.current_day,
        water_change=net_changes.get("water", 0.0),
        oxygen_change=net_changes.get("oxygen", 0.0),
        food_change=net_changes.get("food", 0.0),
        energy_change=net_changes.get("energy", 0.0),
        build_credits_change=0.0,  # Credits don't change from daily calculation
        event_description=f"Event: {event_name}" if event_name else "Normal day"
    )
    session.add(daily_log)
    
    # Commit all changes
    session.commit()
    session.refresh(mission)
    session.refresh(resource)
    
    # Build response
    return AdvanceDayResponse(
        success=True,
        message="Day advanced successfully",
        day=mission.current_day,
        resources=updated_resources,
        net_changes=net_changes,
        event=event_effects,
        daily_log=DailyLogResponse(
            id=daily_log.id,
            day=daily_log.day,
            water_change=daily_log.water_change,
            oxygen_change=daily_log.oxygen_change,
            food_change=daily_log.food_change,
            energy_change=daily_log.energy_change,
            build_credits_change=daily_log.build_credits_change,
            event_description=daily_log.event_description,
            created_at=daily_log.created_at.isoformat() if daily_log.created_at else None
        )
    )
