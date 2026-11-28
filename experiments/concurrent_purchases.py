from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from time import perf_counter
from uuid import uuid4

from mysql.connector import Error
from app.database import connect_mysql


INITIAL_TICKETS = 10
TOTAL_REQUESTS = 20
USER_ID = 1

barrier = Barrier(TOTAL_REQUESTS)


def setup_experiment():
    connection = connect_mysql()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO ticket_types
                (event_id, ticket_name, price,
                 total_quantity, available_quantity)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            101,
            f"Concurrency Test {uuid4().hex[:8]}",
            10.00,
            INITIAL_TICKETS,
            INITIAL_TICKETS
        ))

        ticket_type_id = cursor.lastrowid
        connection.commit()

        return ticket_type_id

    finally:
        cursor.close()
        connection.close()


def attempt_purchase(ticket_type_id):
    connection = None
    cursor = None

    try:
        connection = connect_mysql()
        cursor = connection.cursor()

        barrier.wait(timeout=30)

        cursor.callproc("purchase_tickets", (
            USER_ID,
            ticket_type_id,
            1,
            "Test Payment"
        ))

        for result in cursor.stored_results():
            result.fetchall()

        return "Success"

    except Error as error:
        if connection:
            connection.rollback()

        if (
            error.sqlstate == "45000"
            and "Not enough tickets available" in str(error)
        ):
            return "Rejected"

        return f"Error: {error}"

    except Exception as error:
        return f"Error: {error}"

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


def verify_results(ticket_type_id):
    connection = connect_mysql()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT available_quantity
            FROM ticket_types
            WHERE ticket_type_id = %s
        """, (ticket_type_id,))

        remaining = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0)
            FROM order_items
            WHERE ticket_type_id = %s
        """, (ticket_type_id,))

        sold = cursor.fetchone()[0]

        return remaining, sold

    finally:
        cursor.close()
        connection.close()


def main():
    ticket_type_id = setup_experiment()

    print("The Crowd Hub - Concurrent Purchase Experiment")
    print(f"Test ticket type ID: {ticket_type_id}")
    print(f"Initial tickets: {INITIAL_TICKETS}")
    print(f"Concurrent requests: {TOTAL_REQUESTS}")
    print("Tickets per request: 1")

    start = perf_counter()

    with ThreadPoolExecutor(max_workers=TOTAL_REQUESTS) as executor:
        results = list(executor.map(
            attempt_purchase,
            [ticket_type_id] * TOTAL_REQUESTS
        ))

    elapsed = perf_counter() - start

    successful = results.count("Success")
    rejected = results.count("Rejected")
    errors = TOTAL_REQUESTS - successful - rejected

    remaining, sold = verify_results(ticket_type_id)

    print("\nExperiment Results")
    print("--------------------------------------------")
    print(f"Successful purchases: {successful}")
    print(f"Rejected purchases: {rejected}")
    print(f"Unexpected errors: {errors}")
    print(f"Tickets sold: {sold}")
    print(f"Remaining inventory: {remaining}")
    print(f"Execution time: {elapsed:.4f} seconds")
    print(f"Overselling detected: {'Yes' if sold > INITIAL_TICKETS else 'No'}")
    print("--------------------------------------------")

    passed = (
        successful == INITIAL_TICKETS
        and rejected == TOTAL_REQUESTS - INITIAL_TICKETS
        and errors == 0
        and remaining == 0
        and sold == INITIAL_TICKETS
    )

    print(f"Experiment status: {'PASSED' if passed else 'FAILED'}")

    if errors:
        for result in results:
            if result.startswith("Error:"):
                print(result)


if __name__ == "__main__":
    main()