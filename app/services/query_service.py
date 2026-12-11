"""Runs the project's SQL, MongoDB and Redis queries for the web page.

The SQL text is read straight from mysql/queries.sql and the MongoDB text
from mongodb/queries.js, so the page always shows the queries in those files.
"""
import re
import time
from pathlib import Path

from fastapi.encoders import jsonable_encoder

from app.database import connect_mysql, connect_mongodb, connect_redis

ROOT = Path(__file__).resolve().parents[2]

SQL_INFO = [
    ("Events at a particular venue", "Joins events with venues and keeps the events at venue 2."),
    ("All tickets bought by a user", "Joins five tables (users, orders, order_items, ticket_types, events) for user 1."),
    ("Total tickets sold per event", "LEFT JOIN keeps events with no sales at 0; GROUP BY adds up the quantities."),
    ("Remaining inventory for an event", "Each ticket type for event 101 with its total and remaining tickets."),
    ("Total revenue per event", "SUM(quantity × unit_price), using the price paid at the time of purchase."),
    ("Customers who bought the most tickets", "Groups order items by customer and sorts by tickets bought."),
    ("Events with sales over $100", "GROUP BY with HAVING to keep only events above $100 in sales."),
    ("Monthly ticket revenue", "DATE_FORMAT groups payments by month."),
]

MONGO_INFO = [
    ("Events tagged “Students”", "Matches a value inside the tags array, with a projection.",
     {"tags": "Students"}, {"_id": 0, "eventId": 1, "title": 1, "tags": 1}),
    ("Events with speaker Aiko Tanaka", "Dot notation searches inside the embedded speakers array.",
     {"speakers.name": "Aiko Tanaka"}, {"_id": 0, "title": 1, "speakers": 1}),
    ("Events with a review rated above 4", "$gt on a field inside the embedded reviews.",
     {"reviews.rating": {"$gt": 4}}, {"_id": 0, "title": 1, "reviews": 1}),
    ("Aiko Tanaka speaking on Character Design", "$elemMatch: both conditions must hold for the same speaker.",
     {"speakers": {"$elemMatch": {"name": "Aiko Tanaka", "topics": "Character Design"}}},
     {"_id": 0, "title": 1, "speakers": 1}),
    ("Concerts in the Indie genre", "Matches a value inside the genres array.",
     {"genres": "Indie"}, {"_id": 0, "title": 1, "genres": 1}),
    ("Gaming or anime events", "$or combines two conditions.",
     {"$or": [{"tags": "Gaming"}, {"tags": "Anime"}]}, {"_id": 0, "title": 1, "tags": 1}),
    ("Career workshops of 60+ minutes", "$and with $gte on the workshop length.",
     {"$and": [{"tags": "Career"}, {"durationMinutes": {"$gte": 60}}]},
     {"_id": 0, "title": 1, "durationMinutes": 1, "instructor": 1}),
    ("Vendors selling handmade crafts", "$elemMatch on the products each vendor sells.",
     {"vendors": {"$elemMatch": {"products": "Handmade Crafts"}}}, {"_id": 0, "title": 1, "vendors": 1}),
]

MONGO_OPS = [
    ("Update: add an activity to Night Market", "updateOne with $addToSet adds a value to the activities array only if it isn't already there.",
     """db.event_content.updateOne(
    { eventId: 106 },
    { $addToSet: { activities: "Lantern Decorating" } }
)

db.event_content.findOne(
    { eventId: 106 },
    { _id: 0, title: 1, activities: 1 }
)"""),
    ("Insert and delete a temporary event", "insertOne adds a document, deleteOne removes it, and countDocuments shows the count at each step.",
     """db.event_content.insertOne({
    eventId: 999,
    title: "Cancelled Test Event",
    tags: ["Temporary"]
})

db.event_content.countDocuments()

db.event_content.deleteOne({ eventId: 999 })

db.event_content.countDocuments()"""),
    ("Indexes on event_content", "Lists the collection's indexes, including the unique index on eventId.",
     "db.event_content.getIndexes()"),
]

REDIS_INFO = [
    ("Trending events", "Sorted set: every event view runs ZINCRBY, and this reads the top 10.",
     "ZREVRANGE events:trending 0 9 WITHSCORES"),
    ("Cached event pages", "Event pages saved with SETEX for 60 seconds and removed with DEL after a purchase.",
     "SCAN 0 MATCH event:*:cache\nTTL event:<id>:cache"),
]


def _sql_statements():
    text = (ROOT / "mysql" / "queries.sql").read_text(encoding="utf-8")
    parts = [p.strip() for p in text.split(";")]
    return [p + ";" for p in parts if p and not p.upper().startswith("USE ")]


def _mongo_snippets():
    text = (ROOT / "mongodb" / "queries.js").read_text(encoding="utf-8")
    found = re.findall(r"(db\.event_content\.find\([\s\S]*?\))\.toArray\(\)", text)
    return found


def query_catalog():
    sql = _sql_statements()
    mongo = _mongo_snippets()
    items = []
    for i, (title, about) in enumerate(SQL_INFO):
        items.append({"id": f"sql-{i + 1}", "database": "MySQL", "number": i + 1,
                      "title": title, "about": about, "code": sql[i] if i < len(sql) else ""})
    for i, (title, about, _f, _p) in enumerate(MONGO_INFO):
        items.append({"id": f"mongo-{i + 1}", "database": "MongoDB", "number": i + 1,
                      "title": title, "about": about, "code": mongo[i] if i < len(mongo) else ""})
    for j, (title, about, code) in enumerate(MONGO_OPS):
        n = len(MONGO_INFO) + j + 1
        items.append({"id": f"mongo-{n}", "database": "MongoDB", "number": n,
                      "title": title, "about": about, "code": code})
    for i, (title, about, code) in enumerate(REDIS_INFO):
        items.append({"id": f"redis-{i + 1}", "database": "Redis", "number": i + 1,
                      "title": title, "about": about, "code": code})
    return items


def _run_sql(n):
    statement = _sql_statements()[n - 1]
    connection = connect_mysql()
    cursor = connection.cursor()
    try:
        cursor.execute(statement)
        columns = list(cursor.column_names)
        rows = [list(r) for r in cursor.fetchall()]
    finally:
        cursor.close()
        connection.close()
    return columns, rows


def _run_mongo(n):
    if n > len(MONGO_INFO):
        return _run_mongo_op(n - len(MONGO_INFO))
    _t, _a, query_filter, projection = MONGO_INFO[n - 1]
    client = connect_mongodb()
    try:
        docs = list(client["crowd_hub"]["event_content"].find(query_filter, projection))
    finally:
        client.close()
    columns = []
    for d in docs:
        for k in d:
            if k not in columns:
                columns.append(k)
    rows = [[d.get(c) for c in columns] for d in docs]
    return columns, rows


def _run_mongo_op(k):
    client = connect_mongodb()
    collection = client["crowd_hub"]["event_content"]
    try:
        if k == 1:
            result = collection.update_one({"eventId": 106}, {"$addToSet": {"activities": "Lantern Decorating"}})
            doc = collection.find_one({"eventId": 106}, {"_id": 0, "title": 1, "activities": 1}) or {}
            return (["matched", "modified", "title", "activities"],
                    [[result.matched_count, result.modified_count, doc.get("title"), doc.get("activities")]])
        if k == 2:
            collection.delete_many({"eventId": 999})
            rows = [["before insert", collection.count_documents({})]]
            collection.insert_one({"eventId": 999, "title": "Cancelled Test Event", "tags": ["Temporary"]})
            rows.append(["after insertOne", collection.count_documents({})])
            deleted = collection.delete_one({"eventId": 999}).deleted_count
            rows.append([f"after deleteOne ({deleted} deleted)", collection.count_documents({})])
            return ["step", "documents"], rows
        info = collection.index_information()
        return (["name", "key", "unique"],
                [[name, ", ".join(f"{f}: {d}" for f, d in v["key"]), bool(v.get("unique", False))]
                 for name, v in info.items()])
    finally:
        client.close()


def _run_redis(n):
    r = connect_redis()
    if n == 1:
        pairs = r.zrevrange("events:trending", 0, 9, withscores=True)
        return ["event_id", "views"], [[int(k), int(v)] for k, v in pairs]
    rows = []
    for key in r.scan_iter(match="event:*:cache"):
        rows.append([key, r.ttl(key)])
    return ["key", "expires_in_seconds"], sorted(rows)


def run_query(query_id):
    match = re.fullmatch(r"(sql|mongo|redis)-(\d+)", query_id)
    if not match:
        return None
    kind, n = match.group(1), int(match.group(2))
    limits = {"sql": len(SQL_INFO), "mongo": len(MONGO_INFO) + len(MONGO_OPS), "redis": len(REDIS_INFO)}
    if not 1 <= n <= limits[kind]:
        return None
    start = time.perf_counter()
    columns, rows = {"sql": _run_sql, "mongo": _run_mongo, "redis": _run_redis}[kind](n)
    ms = (time.perf_counter() - start) * 1000
    return jsonable_encoder({"id": query_id, "columns": columns, "rows": rows,
                             "row_count": len(rows), "run_ms": round(ms, 2)})


def list_events():
    connection = connect_mysql()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT e.event_id, e.event_name, e.category, e.event_date,
                   v.venue_name, v.location,
                   MIN(t.price) AS from_price,
                   COALESCE(SUM(t.available_quantity), 0) AS tickets_left
            FROM events e
            JOIN venues v ON e.venue_id = v.venue_id
            LEFT JOIN ticket_types t ON e.event_id = t.event_id
            GROUP BY e.event_id, e.event_name, e.category, e.event_date,
                     v.venue_name, v.location
            ORDER BY e.event_date
        """)
        return jsonable_encoder(cursor.fetchall())
    finally:
        cursor.close()
        connection.close()


def list_customers():
    connection = connect_mysql()
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT user_id, first_name, last_name
            FROM users
            WHERE role = 'customer'
            ORDER BY user_id
        """)
        return cursor.fetchall()
    finally:
        cursor.close()
        connection.close()
