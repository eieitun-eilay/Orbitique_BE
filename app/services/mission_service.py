from typing import Optional

from sqlmodel import Session, select

from app.models import Mission, Resource, Building, DailyLog, Base
from app.schemas.mission import (
    MissionCreate,
    MissionDetailResponse,
    GameMode,
)
from app.core.config import GAME_CONFIG


def create_mission(
    mission_data: MissionCreate,
    session: Session
) -> MissionDetailResponse:

    # 1. Determine mission settings
    if mission_data.game_mode == GameMode.GUIDED:

        crew_count = 3
        total_days = 30
        difficulty = "beginner"

        starting_water = GAME_CONFIG["starting_resources"]["water"]
        starting_oxygen = GAME_CONFIG["starting_resources"]["oxygen"]
        starting_food = GAME_CONFIG["starting_resources"]["food"]
        starting_energy = GAME_CONFIG["starting_resources"]["energy"]
        starting_credits = GAME_CONFIG["starting_resources"]["build_credits"]

    else:

        crew_count = mission_data.crew_count
        total_days = mission_data.total_days
        difficulty = mission_data.difficulty.value

        starting_water = (
            mission_data.starting_water
            if mission_data.starting_water is not None
            else GAME_CONFIG["starting_resources"]["water"]
        )

        starting_oxygen = (
            mission_data.starting_oxygen
            if mission_data.starting_oxygen is not None
            else GAME_CONFIG["starting_resources"]["oxygen"]
        )

        starting_food = (
            mission_data.starting_food
            if mission_data.starting_food is not None
            else GAME_CONFIG["starting_resources"]["food"]
        )

        starting_energy = (
            mission_data.starting_energy
            if mission_data.starting_energy is not None
            else GAME_CONFIG["starting_resources"]["energy"]
        )

        starting_credits = (
            mission_data.starting_credits
            if mission_data.starting_credits is not None
            else GAME_CONFIG["starting_resources"]["build_credits"]
        )

    # 2. Create mission
    mission = Mission(
        name=mission_data.name or GAME_CONFIG["default_mission_name"],
        game_mode=mission_data.game_mode.value,
        difficulty=difficulty,
        total_days=total_days,
        crew_count=crew_count
    )

    session.add(mission)
    session.flush()

    # 3. Create initial resources
    resource = Resource(
        mission_id=mission.id,
        water=starting_water,
        oxygen=starting_oxygen,
        food=starting_food,
        energy=starting_energy,
        build_credits=starting_credits
    )

    session.add(resource)

    # 4. Create default buildings
    default_buildings = [
        {
            "building_type": "Water Recycler",
            "level": 1,
            "quantity": 1
        },
        {
            "building_type": "Oxygen Recovery System",
            "level": 1,
            "quantity": 1
        },
        {
            "building_type": "Greenhouse",
            "level": 1,
            "quantity": 1
        },
        {
            "building_type": "Solar Panel",
            "level": 1,
            "quantity": 1
        }
    ]

    for building_data in default_buildings:

        building = Building(
            mission_id=mission.id,
            building_type=building_data["building_type"],
            level=building_data["level"],
            quantity=building_data["quantity"]
        )

        session.add(building)

    # 5. Create initial daily log
    daily_log = DailyLog(
        mission_id=mission.id,
        day=1,
        water_change=0.0,
        oxygen_change=0.0,
        food_change=0.0,
        energy_change=0.0,
        build_credits_change=0.0,
        event_description="Mission started"
    )

    session.add(daily_log)

    # 6. Create base
    base = Base(
        mission_id=mission.id,
        name=f"{mission.name} Base",
        condition=100.0,
        capacity=crew_count * 5,
        maintenance_status="operational"
    )

    session.add(base)

    # 7. Save database changes
    session.commit()

    session.refresh(mission)
    session.refresh(resource)
    session.refresh(base)

    # 8. Get related records
    buildings = session.exec(
        select(Building).where(Building.mission_id == mission.id)
    ).all()

    daily_logs = session.exec(
        select(DailyLog).where(DailyLog.mission_id == mission.id)
    ).all()

    # 9. Build response
    return MissionDetailResponse(
        id=mission.id,
        name=mission.name,
        game_mode=mission.game_mode,
        difficulty=mission.difficulty,
        current_day=mission.current_day,
        total_days=mission.total_days,
        crew_count=mission.crew_count,
        status=mission.status,

        water=resource.water,
        oxygen=resource.oxygen,
        food=resource.food,
        energy=resource.energy,
        build_credits=resource.build_credits,

        buildings=[
            {
                "id": b.id,
                "building_type": b.building_type,
                "level": b.level,
                "quantity": b.quantity,
                "status": b.status
            }
            for b in buildings
        ],

        daily_logs=[
            {
                "id": dl.id,
                "day": dl.day,
                "water_change": dl.water_change,
                "oxygen_change": dl.oxygen_change,
                "food_change": dl.food_change,
                "energy_change": dl.energy_change,
                "build_credits_change": dl.build_credits_change,
                "event_description": dl.event_description,
                "created_at": (
                    dl.created_at.isoformat()
                    if dl.created_at else None
                )
            }
            for dl in daily_logs
        ],

        base={
            "id": base.id,
            "name": base.name,
            "condition": base.condition,
            "capacity": base.capacity,
            "maintenance_status": base.maintenance_status,
            "created_at": (
                base.created_at.isoformat()
                if base.created_at else None
            )
        }
    )


def get_mission_by_id(
    mission_id: int,
    session: Session
) -> Optional[MissionDetailResponse]:

    # 1. Get mission
    mission = session.exec(
        select(Mission).where(Mission.id == mission_id)
    ).first()

    if not mission:
        return None

    # 2. Get resources
    resource = session.exec(
        select(Resource).where(Resource.mission_id == mission_id)
    ).first()

    # 3. Get buildings
    buildings = session.exec(
        select(Building).where(Building.mission_id == mission_id)
    ).all()

    # 4. Get daily logs
    daily_logs = session.exec(
        select(DailyLog)
        .where(DailyLog.mission_id == mission_id)
        .order_by(DailyLog.day.asc())
    ).all()

    # 5. Get base
    base = session.exec(
        select(Base).where(Base.mission_id == mission_id)
    ).first()

    # 6. Build response
    return MissionDetailResponse(
        id=mission.id,
        name=mission.name,
        game_mode=mission.game_mode,
        difficulty=mission.difficulty,
        current_day=mission.current_day,
        total_days=mission.total_days,
        crew_count=mission.crew_count,
        status=mission.status,

        water=resource.water if resource else 0.0,
        oxygen=resource.oxygen if resource else 0.0,
        food=resource.food if resource else 0.0,
        energy=resource.energy if resource else 0.0,
        build_credits=resource.build_credits if resource else 0.0,

        buildings=[
            {
                "id": b.id,
                "building_type": b.building_type,
                "level": b.level,
                "quantity": b.quantity,
                "status": b.status
            }
            for b in buildings
        ],

        daily_logs=[
            {
                "id": dl.id,
                "day": dl.day,
                "water_change": dl.water_change,
                "oxygen_change": dl.oxygen_change,
                "food_change": dl.food_change,
                "energy_change": dl.energy_change,
                "build_credits_change": dl.build_credits_change,
                "event_description": dl.event_description,
                "created_at": (
                    dl.created_at.isoformat()
                    if dl.created_at else None
                )
            }
            for dl in daily_logs
        ],

        base=(
            {
                "id": base.id,
                "name": base.name,
                "condition": base.condition,
                "capacity": base.capacity,
                "maintenance_status": base.maintenance_status,
                "created_at": (
                    base.created_at.isoformat()
                    if base.created_at else None
                )
            }
            if base else None
        )
    )