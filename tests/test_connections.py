from app.database import (
    connect_mysql,
    connect_mongodb,
    connect_redis
)


def test_mysql():
    connection = connect_mysql()

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT DATABASE()")
        database = cursor.fetchone()[0]
        print(f"MySQL connected: {database}")
        cursor.close()
    finally:
        connection.close()


def test_mongodb():
    with connect_mongodb() as client:
        client.admin.command("ping")
        print("MongoDB connected successfully")


def test_redis():
    client = connect_redis()

    try:
        if client.ping():
            print("Redis connected successfully")
    finally:
        client.close()


if __name__ == "__main__":
    print("The Crowd Hub - Database Connection Test")
    print("---------------------------------------")

    for test in (test_mysql, test_mongodb, test_redis):
        try:
            test()
        except Exception as error:
            print(f"{test.__name__} failed: {error}")