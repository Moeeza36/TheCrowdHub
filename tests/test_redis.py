from redis_store.event_cache import (
    cache_event,
    get_cached_event,
    invalidate_event_cache
)
from redis_store.trending import (
    record_event_view,
    get_trending_events
)
from app.database import connect_redis


print("The Crowd Hub - Redis Test")

print("\nCache Test")

event = {
    "event_id": 101,
    "event_name": "Coachella",
    "category": "Concert"
}

invalidate_event_cache(101)

print("Cache miss:", get_cached_event(101))

cache_event(101, event)

print("Cache hit:", get_cached_event(101))

redis_client = connect_redis()

print("Cache TTL:", redis_client.ttl("event:101:cache"))

invalidate_event_cache(101)

print("After invalidation:", get_cached_event(101))


print("\nTrending Events Test")

redis_client.delete("events:trending")

for event_id in [101, 101, 101, 102, 102, 103]:
    record_event_view(event_id)

for event in get_trending_events():
    print(event)