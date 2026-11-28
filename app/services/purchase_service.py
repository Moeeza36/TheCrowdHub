from app.database import connect_mysql
from redis_store.event_cache import invalidate_event_cache


def purchase_tickets(user_id, ticket_type_id, quantity, payment_method):
    connection = connect_mysql()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT event_id
            FROM ticket_types
            WHERE ticket_type_id = %s
            """,
            (ticket_type_id,)
        )

        ticket = cursor.fetchone()

        if ticket is None:
            raise ValueError("Ticket type not found")

        event_id = ticket["event_id"]

        cursor.callproc(
            "purchase_tickets",
            (
                user_id,
                ticket_type_id,
                quantity,
                payment_method
            )
        )

        result = None

        for stored_result in cursor.stored_results():
            result = stored_result.fetchone()

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

    invalidate_event_cache(event_id)

    return result