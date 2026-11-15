from typing import Optional

from sqlmodel import Session, select

from app.models import Mission, Resource, Building, DailyLog, Base

from app.schemas.dashboard import MissionDashboardResponse
from app.schemas.mission import BaseResponse
from app.schemas.resource import ResourceSummary
from app.schemas.building import BuildingStatus

from app.core.config import GAME_CONFIG

from app.services.mission_service import get_mission_by_id


def get_mission_dashboard(
    mission_id: int,
    session: Session
) -> Optional[MissionDashboardResponse]:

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

    if not resource:
        return None

    # 3. Get buildings
    buildings = session.exec(
        select(Building).where(Building.mission_id == mission_id)
    ).all()

    # 4. Get base
    base = session.exec(
        select(Base).where(Base.mission_id == mission_id)
    ).first()

    # 5. Calculate remaining days
    days_remaining = max(
        0,
        mission.total_days - mission.current_day
    )

    # 6. Calculate building production
    building_statuses = []

    for building in buildings:

        building_type = building.building_type
        level = building.level

        production = {}

        if building_type in GAME_CONFIG["building_production"]:

            level_key = f"level_{level}"

            production = GAME_CONFIG["building_production"][
                building_type
            ].get(level_key, {})

        building_statuses.append(
            BuildingStatus(
                building_type=building_type,
                level=level,
                quantity=building.quantity,
                status=building.status,
                production=production
            )
        )

    # 7. Get last event
    last_event = None

    last_log = session.exec(
        select(DailyLog)
        .where(DailyLog.mission_id == mission_id)
        .order_by(DailyLog.id.desc())
    ).first()

    if last_log:

        if (
            last_log.event_description
            and "Event:" in last_log.event_description
        ):

            last_event = {
                "description": last_log.event_description
            }

    # 8. Build dashboard response
    return MissionDashboardResponse(

        mission=get_mission_by_id(
            mission_id,
            session
        ),

        resources=ResourceSummary(

            water=resource.water,
            oxygen=resource.oxygen,
            food=resource.food,
            energy=resource.energy,
            build_credits=resource.build_credits,

            current_day=mission.current_day,
            mission_status=mission.status,
            days_remaining=days_remaining,

            # Base information
            base_name=base.name if base else "Unknown Base",
            base_condition=base.condition if base else 0.0,
            base_capacity=base.capacity if base else 0
        ),

        buildings=building_statuses,

        next_day_available=(
            mission.status == "active"
            and mission.current_day < mission.total_days
        ),

        last_event=last_event
    )


def get_mission_base(
    mission_id: int,
    session: Session
) -> Optional[BaseResponse]:

    # 1. Get base
    base = session.exec(
        select(Base).where(Base.mission_id == mission_id)
    ).first()

    if not base:
        return None

    # 2. Return base information
    return BaseResponse(
        id=base.id,
        name=base.name,
        condition=base.condition,
        capacity=base.capacity,
        maintenance_status=base.maintenance_status,
        created_at=(
            base.created_at.isoformat()
            if base.created_at else None
        )
    )