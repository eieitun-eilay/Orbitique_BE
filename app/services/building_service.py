from typing import List, Optional

from sqlmodel import Session, select

from app.models import Mission, Resource, Building, MissionAction

from app.schemas.mission import (
    BuildRequest,
    BuildResponse
)

from app.schemas.building import (
    UpgradeRequest,
    RepairRequest,
    BuildingResponse,
    BuildingDetailResponse
)

from app.core.config import GAME_CONFIG


def build_structure(
    mission_id: int,
    build_request: BuildRequest,
    session: Session
) -> BuildResponse:

    # 1. Get mission
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()

    if not mission:
        return BuildResponse(
            success=False,
            message="Mission not found",
            updated_resources={}
        )

    # 2. Get resources
    resource = session.exec(
        select(Resource).where(Resource.mission_id == mission_id)
    ).first()

    if not resource:
        return BuildResponse(
            success=False,
            message="Resource record not found",
            updated_resources={}
        )

    # 3. Validate building type
    building_type = build_request.building_type

    if building_type not in GAME_CONFIG["building_costs"]:
        return BuildResponse(
            success=False,
            message=f"Building type '{building_type}' not available for purchase",
            updated_resources={}
        )

    # 4. Get building cost
    cost = GAME_CONFIG["building_costs"][building_type]

    # 5. Check resources
    insufficient_resources = []

    for resource_type, required_amount in cost.items():

        if not hasattr(resource, resource_type):
            insufficient_resources.append(
                f"{resource_type} (invalid resource type)"
            )
            continue

        current_amount = getattr(resource, resource_type)

        if current_amount < required_amount:
            insufficient_resources.append(
                f"{resource_type}: need {required_amount}, "
                f"have {current_amount}"
            )

    if insufficient_resources:
        return BuildResponse(
            success=False,
            message="Insufficient resources for construction",
            updated_resources={
                "water": resource.water,
                "oxygen": resource.oxygen,
                "food": resource.food,
                "energy": resource.energy,
                "build_credits": resource.build_credits
            }
        )

    # 6. Deduct resources
    for resource_type, required_amount in cost.items():

        setattr(
            resource,
            resource_type,
            getattr(resource, resource_type) - required_amount
        )

    # 7. Create building
    building = Building(
        mission_id=mission_id,
        building_type=building_type,
        level=build_request.level,
        quantity=1
    )

    session.add(building)
    session.flush()

    # 8. Record action
    action = MissionAction(
        mission_id=mission_id,
        action_type="build",
        target=building_type,
        details=f"Built {building_type} (Level {build_request.level})",
        cost=cost,
        result="success"
    )

    session.add(action)

    # 9. Save changes
    session.commit()
    session.refresh(resource)
    session.refresh(building)

    return BuildResponse(
        success=True,
        message=f"Successfully built {building_type} (Level {build_request.level})",
        updated_resources={
            "water": resource.water,
            "oxygen": resource.oxygen,
            "food": resource.food,
            "energy": resource.energy,
            "build_credits": resource.build_credits
        },
        new_building_id=building.id
    )


def upgrade_building(
    mission_id: int,
    building_id: int,
    upgrade_request: UpgradeRequest,
    session: Session
) -> BuildResponse:

    # 1. Check mission
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()

    if not mission:
        return BuildResponse(
            success=False,
            message="Mission not found",
            updated_resources={}
        )

    # 2. Get building
    building = session.exec(
        select(Building).where(
            Building.id == building_id,
            Building.mission_id == mission_id
        )
    ).first()

    if not building:
        return BuildResponse(
            success=False,
            message="Building not found",
            updated_resources={}
        )

    # 3. Validate level
    if upgrade_request.level <= building.level:
        return BuildResponse(
            success=False,
            message="Upgrade level must be greater than current level",
            updated_resources={}
        )

    # 4. Get upgrade cost
    building_type = building.building_type

    cost_key = (
        f"{building_type.lower().replace(' ', '_')}_upgrade_cost"
    )

    upgrade_cost = GAME_CONFIG.get(
        "building_upgrade_costs", {}
    ).get(cost_key, {})

    if not upgrade_cost:
        return BuildResponse(
            success=False,
            message=f"No upgrade cost defined for {building_type}",
            updated_resources={}
        )

    # 5. Get resources
    resource = session.exec(
        select(Resource).where(Resource.mission_id == mission_id)
    ).first()

    if not resource:
        return BuildResponse(
            success=False,
            message="Resource record not found",
            updated_resources={}
        )

    # 6. Check resources
    for resource_type, required_amount in upgrade_cost.items():

        if not hasattr(resource, resource_type):
            return BuildResponse(
                success=False,
                message=f"Invalid resource type: {resource_type}",
                updated_resources={}
            )

        current_amount = getattr(resource, resource_type)

        if current_amount < required_amount:
            return BuildResponse(
                success=False,
                message="Insufficient resources for upgrade",
                updated_resources={
                    "water": resource.water,
                    "oxygen": resource.oxygen,
                    "food": resource.food,
                    "energy": resource.energy,
                    "build_credits": resource.build_credits
                }
            )

    # 7. Deduct resources
    for resource_type, required_amount in upgrade_cost.items():

        setattr(
            resource,
            resource_type,
            getattr(resource, resource_type) - required_amount
        )

    # 8. Update building
    building.level = upgrade_request.level
    building.status = "operational"

    # 9. Record action
    action = MissionAction(
        mission_id=mission_id,
        action_type="upgrade",
        target=building_type,
        details=f"Upgraded to level {upgrade_request.level}",
        cost=upgrade_cost,
        result="success"
    )

    session.add(action)

    # 10. Save changes
    session.commit()
    session.refresh(resource)
    session.refresh(building)

    return BuildResponse(
        success=True,
        message=f"Successfully upgraded {building_type} to level {upgrade_request.level}",
        updated_resources={
            "water": resource.water,
            "oxygen": resource.oxygen,
            "food": resource.food,
            "energy": resource.energy,
            "build_credits": resource.build_credits
        },
        new_building_id=building.id
    )


def repair_building(
    mission_id: int,
    building_id: int,
    session: Session
) -> BuildResponse:

    # 1. Check mission
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()

    if not mission:
        return BuildResponse(
            success=False,
            message="Mission not found",
            updated_resources={}
        )

    # 2. Get building
    building = session.exec(
        select(Building).where(
            Building.id == building_id,
            Building.mission_id == mission_id
        )
    ).first()

    if not building:
        return BuildResponse(
            success=False,
            message="Building not found",
            updated_resources={}
        )

    if building.status == "operational":
        return BuildResponse(
            success=False,
            message="Building is already operational",
            updated_resources={}
        )

    # 3. Get resources
    resource = session.exec(
        select(Resource).where(Resource.mission_id == mission_id)
    ).first()

    if not resource:
        return BuildResponse(
            success=False,
            message="Resource record not found",
            updated_resources={}
        )

    # 4. Repair cost
    repair_cost = {
        "build_credits": 10.0
    }

    if resource.build_credits < repair_cost["build_credits"]:
        return BuildResponse(
            success=False,
            message="Insufficient resources for repair",
            updated_resources={
                "water": resource.water,
                "oxygen": resource.oxygen,
                "food": resource.food,
                "energy": resource.energy,
                "build_credits": resource.build_credits
            }
        )

    # 5. Deduct cost
    resource.build_credits -= repair_cost["build_credits"]

    # 6. Repair building
    building.status = "operational"

    # 7. Record action
    action = MissionAction(
        mission_id=mission_id,
        action_type="repair",
        target=building.building_type,
        details="Repaired damaged building",
        cost=repair_cost,
        result="success"
    )

    session.add(action)

    # 8. Save changes
    session.commit()
    session.refresh(resource)
    session.refresh(building)

    return BuildResponse(
        success=True,
        message=f"Successfully repaired {building.building_type}",
        updated_resources={
            "water": resource.water,
            "oxygen": resource.oxygen,
            "food": resource.food,
            "energy": resource.energy,
            "build_credits": resource.build_credits
        },
        new_building_id=building.id
    )


def get_mission_buildings(
    mission_id: int,
    session: Session
) -> List[BuildingResponse]:

    buildings = session.exec(
        select(Building).where(Building.mission_id == mission_id)
    ).all()

    return [
        BuildingResponse(
            id=b.id,
            building_type=b.building_type,
            level=b.level,
            quantity=b.quantity,
            status=b.status
        )
        for b in buildings
    ]


def get_building_detail(
    mission_id: int,
    building_id: int,
    session: Session
) -> Optional[BuildingDetailResponse]:

    # 1. Check mission
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()

    if not mission:
        return None

    # 2. Get building
    building = session.exec(
        select(Building).where(
            Building.id == building_id,
            Building.mission_id == mission_id
        )
    ).first()

    if not building:
        return None

    building_type = building.building_type

    # 3. Get production information
    production = {}
    effect_description = ""

    building_production = GAME_CONFIG.get(
        "building_production", {}
    )

    if building_type in building_production:

        level_key = f"level_{building.level}"

        production = building_production[building_type].get(
            level_key, {}
        )

        effects = []

        for resource_type, amount in production.items():

            if amount > 0:
                effects.append(f"+{amount:.1f} {resource_type}")
            else:
                effects.append(f"{amount:.1f} {resource_type}")

        if effects:
            effect_description = "Produces " + ", ".join(effects)

    # 4. Get upgrade cost
    cost_key = (
        f"{building_type.lower().replace(' ', '_')}_upgrade_cost"
    )

    upgrade_cost = GAME_CONFIG.get(
        "building_upgrade_costs", {}
    ).get(cost_key)

    # 5. Get repair cost
    repair_cost = {
        "build_credits": 10.0
    }

    # 6. Determine available actions
    if building.status == "operational":
        available_actions = ["upgrade", "repair"]
    else:
        available_actions = ["repair"]

    # 7. Return detail
    return BuildingDetailResponse(
        id=building.id,
        building_type=building.building_type,
        level=building.level,
        quantity=building.quantity,
        status=building.status,
        condition=building.condition,
        operational_status=building.operational_status,
        daily_production=production,
        upgrade_cost=upgrade_cost,
        repair_cost=repair_cost,
        available_actions=available_actions,
        effect_description=(
            effect_description
            or f"{building.building_type} (Level {building.level})"
        )
    )