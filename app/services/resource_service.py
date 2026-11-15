from app.core.config import GAME_CONFIG
from app.models import Building
from typing import Dict, List, Any, Tuple, Union


def calculate_daily_consumption(crew_count: int) -> Dict[str, float]:
    """Calculate daily consumption based on crew count"""
    base_consumption = GAME_CONFIG["base_daily_consumption"]
    per_crew = GAME_CONFIG["resource_consumption_per_crew"]
    
    # For crew counts other than 3, scale consumption proportionally
    if crew_count != 3:
        # Use per-crew calculation for more accurate scaling
        return {
            "water": crew_count * per_crew["water"],
            "oxygen": crew_count * per_crew["oxygen"],
            "food": crew_count * per_crew["food"],
            "energy": crew_count * per_crew["energy"]
        }
    else:
        return base_consumption


def calculate_building_production(buildings: List[Building], crew_count: int) -> Dict[str, float]:
    """Calculate total production from all buildings"""
    production = {
        "water": 0.0,
        "oxygen": 0.0,
        "food": 0.0,
        "energy": 0.0
    }
    
    for building in buildings:
        building_type = building.building_type
        level = building.level
        
        # Get production values for this building type and level
        if building_type in GAME_CONFIG["building_production"]:
            level_key = f"level_{level}"
            if level_key in GAME_CONFIG["building_production"][building_type]:
                level_production = GAME_CONFIG["building_production"][building_type][level_key]
                for resource, amount in level_production.items():
                    if resource in production:
                        production[resource] += amount * building.quantity
    
    return production


def calculate_net_changes(consumption: Dict[str, float], production: Dict[str, float], 
                         resources: Dict[str, float], event_effects: Dict[str, Any]) -> Dict[str, float]:
    """Calculate net changes for each resource"""
    net_changes = {}
    
    # Calculate net changes
    for resource in ["water", "oxygen", "food", "energy"]:
        # Base calculation: production - consumption
        net_change = production.get(resource, 0.0) - consumption.get(resource, 0.0)
        
        # Apply event effects
        if "solar_production_multiplier" in event_effects and resource == "energy":
            # Adjust solar production multiplier
            pass
        
        net_changes[resource] = net_change
    
    return net_changes


def update_resources(resources: Dict[str, float], net_changes: Dict[str, float], 
                    max_resources: Dict[str, float]) -> Dict[str, float]:
    """Update resources with net changes and apply limits"""
    updated_resources = resources.copy()
    
    for resource, change in net_changes.items():
        if resource in updated_resources:
            updated_resources[resource] += change
            
            # Apply maximum limits
            if resource in max_resources:
                updated_resources[resource] = min(updated_resources[resource], max_resources[resource])
            
            # Ensure no negative resources (except possibly credits)
            if resource != "build_credits":
                updated_resources[resource] = max(updated_resources[resource], 0.0)
    
    return updated_resources
