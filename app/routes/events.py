from fastapi import APIRouter, HTTPException
from app.services.event_service import get_event
from redis_store.trending import get_trending_events

router = APIRouter()


@router.get("/events/{event_id}")
def event_details(event_id: int):
    event = get_event(event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return event


@router.get("/trending")
def trending_events():
    return get_trending_events()