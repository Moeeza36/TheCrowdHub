from app.database import connect_redis

TRENDING_KEY = "events:trending"


def record_event_view(event_id):
    redis_client = connect_redis()

    redis_client.zincrby(
        TRENDING_KEY,
        1,
        str(event_id)
    )


def get_trending_events(limit=10):
    redis_client = connect_redis()

    events = redis_client.zrevrange(
        TRENDING_KEY,
        0,
        limit - 1,
        withscores=True
    )

    return [
        {
            "event_id": int(event_id),
            "views": int(score)
        }
        for event_id, score in events
    ]