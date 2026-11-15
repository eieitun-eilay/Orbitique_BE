from sqlmodel import Session
from app.core.config import GAME_CONFIG
from app.models import Mission, Resource, Building
from app.schemas.event import EventDecisionRequest, EventDecisionResponse
from typing import Dict, List, Any, Tuple, Union


def apply_event_effects(event_name: str, resources: Dict[str, float], buildings: List[Building], 
                       crew_count: int, solar_production_multiplier: float = 1.0) -> Tuple[Dict[str, float], List[Building], Dict[str, Any]]:
    """Apply event effects to resources and buildings"""
    event_config = GAME_CONFIG["events"].get(event_name)
    if not event_config:
        return resources, buildings, {}
    
    # Apply base effects
    new_resources = resources.copy()
    new_buildings = buildings.copy()
    
    effects = event_config.get("effects", {})
    
    for effect_type, effect_value in effects.items():
        if effect_type == "water":
            new_resources["water"] += effect_value
        elif effect_type == "oxygen":
            new_resources["oxygen"] += effect_value
        elif effect_type == "food":
            new_resources["food"] += effect_value
        elif effect_type == "energy":
            new_resources["energy"] += effect_value
        elif effect_type == "solar_production":
            # This affects production calculation, not immediate resources
            solar_production_multiplier *= (1 + effect_value)
        elif effect_type == "building_stopped":
            # Mark buildings as stopped (handled in production calculation)
            pass
        elif effect_type == "building_efficiency":
            # Increase efficiency of all buildings
            pass
    
    return new_resources, new_buildings, {"solar_production_multiplier": solar_production_multiplier}


def handle_event_decision(mission_id: int, decision_request: EventDecisionRequest, session: Session) -> EventDecisionResponse:
    """Handle player decisions for game events"""
    # For now, implement basic decision handling
    # In a full implementation, this would modify resources based on the decision
    
    # Get mission and resources
    from sqlmodel import select
    from app.db.database import get_session
    
    mission = session.exec(select(Mission).where(Mission.id == mission_id)).first()
    if not mission:
        return EventDecisionResponse(
            success=False, 
            message="Mission not found", 
            updated_resources={}, 
            event_resolution=""
        )
    
    resource = session.exec(select(Resource).where(Resource.mission_id == mission_id)).first()
    if not resource:
        return EventDecisionResponse(
            success=False, 
            message="Resource record not found", 
            updated_resources={}, 
            event_resolution=""
        )
    
    # Get event configuration
    event_config = GAME_CONFIG["events"].get(decision_request.event_id)
    if not event_config:
        return EventDecisionResponse(
            success=False, 
            message=f"Event '{decision_request.event_id}' not found", 
            updated_resources={}, 
            event_resolution=""
        )
    
    # Find the selected decision
    selected_decision = None
    for decision in event_config.get("decisions", []):
        if decision.get("id") == decision_request.decision_id:
            selected_decision = decision
            break
    
    if not selected_decision:
        return EventDecisionResponse(
            success=False,
            message=f'Decision "{decision_request.decision_id}" not found for event "{decision_request.event_id}"',
            updated_resources={},
            event_resolution=""
        )
    
    # Apply decision effects to resources
    updated_resources = {
        "water": resource.water,
        "oxygen": resource.oxygen,
        "food": resource.food,
        "energy": resource.energy,
        "build_credits": resource.build_credits
    }
    
    decision_effect = selected_decision.get("effect", {})
    for resource_type, amount in decision_effect.items():
        if resource_type in updated_resources:
            updated_resources[resource_type] += amount
            
            # Ensure non-negative resources (except credits)
            if resource_type != "build_credits":
                updated_resources[resource_type] = max(updated_resources[resource_type], 0.0)
    
    # Update resource record
    resource.water = updated_resources["water"]
    resource.oxygen = updated_resources["oxygen"]
    resource.food = updated_resources["food"]
    resource.energy = updated_resources["energy"]
    resource.build_credits = updated_resources["build_credits"]
    
    # Commit changes
    session.commit()
    session.refresh(resource)
    
    return EventDecisionResponse(
        success=True,
        message=f"Decision '{selected_decision['label']}' applied successfully",
        updated_resources=updated_resources,
        event_resolution=selected_decision.get("description", "")
    )
