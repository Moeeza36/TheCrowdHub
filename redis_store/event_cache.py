import json
from app.database import connect_redis

CACHE_TTL = 60


def get_cached_event(event_id):
    redis_client = connect_redis()
    key = f"event:{event_id}:cache"

    cached_data = redis_client.get(key)

    if cached_data is not None:
        return json.loads(cached_data)

    return None


def cache_event(event_id, event_data):
    redis_client = connect_redis()
    key = f"event:{event_id}:cache"

    redis_client.setex(
        key,
        CACHE_TTL,
        json.dumps(event_data, default=str)
    )


def invalidate_event_cache(event_id):
    redis_client = connect_redis()
    key = f"event:{event_id}:cache"

    redis_client.delete(key)


def get_cache_ttl(event_id):
    redis_client = connect_redis()
    return redis_client.ttl(f"event:{event_id}:cache")
