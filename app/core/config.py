GAME_CONFIG = {
    # Mission Basics
    "default_mission_duration": 30,
    "default_crew_count": 3,
    "default_mission_name": "Survive on the Moon",

    # Starting Resources
    "starting_resources": {
        "water": 300.0,
        "oxygen": 90.0,
        "food": 90.0,
        "energy": 180.0,
        "build_credits": 100.0,
    },

    # Resource Limits
    "max_resources": {
        "water": 500.0,
        "oxygen": 150.0,
        "food": 200.0,
        "energy": 250.0,
        "build_credits": 1000.0,
    },

    # Base Daily Consumption (for 3 crew members)
    "base_daily_consumption": {
        "water": 12.0,
        "oxygen": 6.0,
        "food": 4.5,
        "energy": 10.0,
    },

    # Building Production Values (Level 1)
    "building_production": {
        "Water Recycler": {
            "level_1": {"water": 8.0, "energy": -5.0},
            "level_2": {"water": 13.0, "energy": -7.0},
            "level_3": {"water": 18.0, "energy": -9.0}
        },
        "Oxygen Recovery System": {
            "level_1": {"oxygen": 4.0, "energy": -8.0},
            "level_2": {"oxygen": 7.0, "energy": -12.0},
            "level_3": {"oxygen": 10.0, "energy": -16.0}
        },
        "Greenhouse": {
            "level_1": {"food": 2.0, "water": -3.0, "energy": -10.0},
            "level_2": {"food": 4.0, "water": -5.0, "energy": -15.0},
            "level_3": {"food": 6.0, "water": -7.0, "energy": -20.0}
        },
        "Solar Panel": {
            "level_1": {"energy": 40.0},
            "level_2": {"energy": 60.0},
            "level_3": {"energy": 80.0}
        }
    },

    # Building Costs (for construction)
    "building_costs": {
        "Water Recycler": {"water": 100.0, "energy": 150.0, "food": 20.0},
        "Oxygen Generator": {"oxygen": 80.0, "energy": 120.0, "water": 50.0},
        "Greenhouse": {"food": 120.0, "water": 80.0, "energy": 200.0},
        "Solar Panel": {"energy": 180.0, "water": 30.0, "food": 15.0},
        "Storage Facility": {"water": 150.0, "energy": 100.0, "food": 40.0}
    },
    
    # Building Upgrade Costs
    "building_upgrade_costs": {
        "water_recycler": {"water": 50.0, "energy": 75.0},
        "oxygen_generator": {"oxygen": 40.0, "energy": 60.0},
        "greenhouse": {"food": 60.0, "energy": 100.0},
        "solar_panel": {"energy": 90.0, "water": 20.0},
        "storage_facility": {"water": 75.0, "energy": 50.0}
    },

    # Event Definitions
    "events": {
        "Solar Storm": {
            "probability": 0.15,
            "duration": 1,
            "effects": {"solar_production": -0.5},
            "decisions": [
                {
                    "id": "protect_equipment",
                    "label": "Protect the equipment",
                    "effect": {"energy": -15.0},
                    "description": "Spend 15 energy to protect solar panels"
                },
                {
                    "id": "do_nothing",
                    "label": "Do nothing",
                    "effect": {},
                    "description": "Solar production decreases by 50% for 1 day"
                }
            ]
        },
        "Equipment Failure": {
            "probability": 0.10,
            "duration": 1,
            "effects": {"building_stopped": ["Solar Panel"]},
            "decisions": [
                {
                    "id": "repair_immediately",
                    "label": "Repair immediately",
                    "effect": {"energy": -20.0, "build_credits": -10.0},
                    "description": "Spend 20 energy and 10 credits to repair"
                },
                {
                    "id": "wait_and_see",
                    "label": "Wait and see",
                    "effect": {},
                    "description": "Production stops for 1 day, may cause cascading failures"
                }
            ]
        },
        "Water Leak": {
            "probability": 0.08,
            "duration": 1,
            "effects": {"water": -20.0},
            "decisions": [
                {
                    "id": "seal_leak",
                    "label": "Seal the leak",
                    "effect": {"energy": -10.0},
                    "description": "Spend 10 energy to seal the water leak"
                },
                {
                    "id": "ignore_leak",
                    "label": "Ignore the leak",
                    "effect": {},
                    "description": "Lose 20 water immediately, risk of more damage"
                }
            ]
        },
        "Dust Accumulation": {
            "probability": 0.12,
            "duration": 1,
            "effects": {"solar_production": -0.3},
            "decisions": [
                {
                    "id": "clean_panels",
                    "label": "Clean solar panels",
                    "effect": {"energy": -5.0},
                    "description": "Spend 5 energy to clean dust from solar panels"
                },
                {
                    "id": "let_it_accumulate",
                    "label": "Let it accumulate",
                    "effect": {},
                    "description": "Solar production decreases by 30% for 1 day"
                }
            ]
        },
        "Successful Maintenance": {
            "probability": 0.05,
            "duration": 1,
            "effects": {"building_efficiency": 0.1},
            "decisions": []
        }
    },

    # Game Balance Constants
    "resource_consumption_per_crew": {
        "water": 4.0,
        "oxygen": 2.0,
        "food": 1.5,
        "energy": 3.33  # Approximate base energy consumption per crew member
    }
}