from fastapi import APIRouter, HTTPException
from app.services.event_service import get_event_with_source
from redis_store.event_cache import get_cache_ttl
from redis_store.trending import get_trending_events

router = APIRouter()


@router.get("/events/{event_id}")
def event_details(event_id: int):
    event, source, load_ms = get_event_with_source(event_id)

    if event is None:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return {
        **event,
        "source": source,
        "load_ms": round(load_ms, 2),
        "cache_expires_in": get_cache_ttl(event_id)
    }


@router.get("/trending")
def trending_events():
    return get_trending_events()
