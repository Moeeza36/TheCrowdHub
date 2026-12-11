import time

from app.database import connect_mysql, connect_mongodb
from redis_store.event_cache import get_cached_event, cache_event
from redis_store.trending import record_event_view


def load_event_from_databases(event_id):
    connection = connect_mysql()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT e.event_id, e.event_name, e.category,
                   e.event_date, v.venue_name, v.location
            FROM events e
            JOIN venues v ON e.venue_id = v.venue_id
            WHERE e.event_id = %s
        """, (event_id,))

        event = cursor.fetchone()

        if event is None:
            return None

        cursor.execute("""
            SELECT ticket_type_id, ticket_name, price,
                   available_quantity
            FROM ticket_types
            WHERE event_id = %s
        """, (event_id,))

        event["tickets"] = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    mongo_client = connect_mongodb()

    try:
        content = mongo_client["crowd_hub"]["event_content"].find_one(
            {"eventId": event_id},
            {"_id": 0}
        )

        event["content"] = content

    finally:
        mongo_client.close()

    return event


def get_event(event_id):
    cached_event = get_cached_event(event_id)

    if cached_event is not None:
        record_event_view(event_id)
        return cached_event

    event = load_event_from_databases(event_id)

    if event is None:
        return None

    cache_event(event_id, event)
    record_event_view(event_id)

    return get_cached_event(event_id) or event


def get_event_with_source(event_id):
    """Same as get_event, but also reports where the event came from
    ("cache" or "database") and how long the lookup took in milliseconds."""
    start = time.perf_counter()
    cached_event = get_cached_event(event_id)

    if cached_event is not None:
        load_ms = (time.perf_counter() - start) * 1000
        record_event_view(event_id)
        return cached_event, "cache", load_ms

    event = load_event_from_databases(event_id)
    load_ms = (time.perf_counter() - start) * 1000

    if event is None:
        return None, None, load_ms

    cache_event(event_id, event)
    record_event_view(event_id)

    return get_cached_event(event_id) or event, "database", load_ms
