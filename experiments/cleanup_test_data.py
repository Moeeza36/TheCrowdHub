from app.database import connect_mysql, connect_redis


TEST_TICKET_ID = 12


def cleanup_test_data():
    connection = connect_mysql()
    cursor = connection.cursor()

    try:
        connection.start_transaction()

        cursor.execute("""
            SELECT event_id, ticket_name
            FROM ticket_types
            WHERE ticket_type_id = %s
            FOR UPDATE
        """, (TEST_TICKET_ID,))

        ticket = cursor.fetchone()

        if not ticket or not ticket[1].startswith("Concurrency Test "):
            raise ValueError("Test ticket type could not be verified.")

        event_id = ticket[0]

        cursor.execute("""
            SELECT order_id
            FROM order_items
            WHERE ticket_type_id = %s
        """, (TEST_TICKET_ID,))

        order_ids = [row[0] for row in cursor.fetchall()]

        if set(order_ids) != set(range(14, 24)):
            raise ValueError("Unexpected test order IDs.")

        for order_id in order_ids:
            cursor.execute("""
                SELECT ticket_type_id
                FROM order_items
                WHERE order_id = %s
                FOR UPDATE
            """, (order_id,))

            if cursor.fetchall() != [(TEST_TICKET_ID,)]:
                raise ValueError("Order contains unexpected items.")

        print("The Crowd Hub - Test Data Cleanup")
        print("--------------------------------------------")

        payments_deleted = 0
        items_deleted = 0
        orders_deleted = 0

        for order_id in order_ids:
            cursor.execute("""
                DELETE FROM payments
                WHERE order_id = %s
                AND payment_method = 'Test Payment'
            """, (order_id,))

            if cursor.rowcount != 1:
                raise ValueError("Unexpected payment record.")

            payments_deleted += cursor.rowcount

            cursor.execute("""
                DELETE FROM order_items
                WHERE order_id = %s
                AND ticket_type_id = %s
            """, (order_id, TEST_TICKET_ID))

            items_deleted += cursor.rowcount

            cursor.execute("""
                DELETE FROM orders
                WHERE order_id = %s
            """, (order_id,))

            orders_deleted += cursor.rowcount

        cursor.execute("""
            DELETE FROM ticket_types
            WHERE ticket_type_id = %s
        """, (TEST_TICKET_ID,))

        tickets_deleted = cursor.rowcount

        if (payments_deleted, items_deleted,
                orders_deleted, tickets_deleted) != (10, 10, 10, 1):
            raise ValueError("Unexpected deletion counts.")

        connection.commit()

        print(f"Payments removed: {payments_deleted}")
        print(f"Order items removed: {items_deleted}")
        print(f"Orders removed: {orders_deleted}")
        print(f"Test ticket types removed: {tickets_deleted}")
        print("MySQL cleanup: SUCCESSFUL")

    except Exception as error:
        connection.rollback()
        print(f"Cleanup failed: {error}")
        print("Transaction rolled back.")
        return

    finally:
        cursor.close()
        connection.close()

    try:
        redis_client = connect_redis()
        redis_client.delete(f"event:{event_id}:cache")
        print("Redis cache invalidated: Yes")
        print("Cleanup status: PASSED")

    except Exception as error:
        print(f"Redis cleanup failed: {error}")
        print("MySQL cleanup committed; Redis cleanup pending.")

    print("--------------------------------------------")


if __name__ == "__main__":
    cleanup_test_data()