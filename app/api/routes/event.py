from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from app.db.database import get_session
from app.schemas.event import EventDecisionRequest, EventDecisionResponse
from app.services.event_service import handle_event_decision


router = APIRouter(
    prefix="/api/v1/missions",
    tags=["events"]
)


@router.post("/{mission_id}/events/decision", response_model=EventDecisionResponse)
def submit_event_decision(
    mission_id: int,
    decision_request: EventDecisionRequest,
    session: Session = Depends(get_session)
):
    """
    Submit player decision for a game event
    """
    try:
        return handle_event_decision(mission_id, decision_request, session)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process event decision: {str(e)}"
        )
