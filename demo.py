"""
The Crowd Hub - live demo.

Run from the project folder while the API is running in another window:
    python demo.py
Press Enter to go to each next step.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from app.database import connect_redis  # noqa: E402

API = "http://127.0.0.1:8000"
EVENT_ID = 101
CACHE_KEY = f"event:{EVENT_ID}:cache"

os.system("")  # turns on colors in the Windows terminal
BLUE, GREEN, RED, DIM, BOLD, END = "\033[94m", "\033[92m", "\033[91m", "\033[2m", "\033[1m", "\033[0m"

r = connect_redis()


def step(number, title):
    input(f"\n{DIM}[press Enter]{END}")
    print(f"\n{BOLD}{BLUE}Step {number}: {title}{END}")
    print(BLUE + "-" * (len(title) + 8) + END)


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req) as resp:
            status, payload = resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as err:
        status, payload = err.code, json.loads(err.read())
    return status, payload, (time.perf_counter() - start) * 1000


def cache_line():
    if r.exists(CACHE_KEY):
        print(f"  Redis key {CACHE_KEY}: {GREEN}cached{END}, expires in {r.ttl(CACHE_KEY)} seconds")
    else:
        print(f"  Redis key {CACHE_KEY}: {RED}not cached{END}")


def show_event(payload):
    c = payload.get("content", {})
    print(f"  Event:      {payload['event_name']} at {payload['venue_name']}, {payload['location']}")
    for t in payload["tickets"]:
        print(f"  Tickets:    {t['ticket_name']} ${t['price']}, {t['available_quantity']} left")
    print(f"  From Mongo: {len(c.get('performers', []))} performers, {len(c.get('reviews', []))} reviews, tags {', '.join(c.get('tags', []))}")


def get_event(label):
    was_cached = bool(r.exists(CACHE_KEY))
    status, payload, ms = call("GET", f"/events/{EVENT_ID}")
    source = f"{GREEN}cache HIT, served from Redis{END}" if was_cached else f"{RED}cache MISS, read MySQL + MongoDB{END}"
    print(f"  GET /events/{EVENT_ID} -> {status} in {ms:.1f} ms  ({source})")
    show_event(payload)
    return payload


# start clean so the first request is always a miss
r.delete(CACHE_KEY)

print(f"\n{BOLD}The Crowd Hub - live demo{END}")
print("Event 101 (Coachella): cache, trending, and purchases")

step(1, "Is event 101 cached?")
cache_line()

step(2, "First request: cache miss")
get_event("first")
cache_line()

step(3, "Same request again: cache hit")
get_event("second")

step(4, "Trending events (Redis sorted set)")
status, payload, ms = call("GET", "/trending")
for rank, e in enumerate(payload, 1):
    print(f"  {rank}. event {e['event_id']}: {e['views']} views")

step(5, "Buy 2 General Admission tickets")
body = {"user_id": 1, "ticket_type_id": 1, "quantity": 2, "payment_method": "Credit Card"}
print(f"  POST /purchase {json.dumps(body)}")
status, payload, ms = call("POST", "/purchase", body)
print(f"  -> {status}: {GREEN}{payload.get('message', payload)}{END}")
cache_line()
print("  (the purchase committed in MySQL, then cleared the cached page)")

step(6, "Load the event again: new ticket count")
get_event("after")

step(7, "Try to buy more tickets than are left")
body = {"user_id": 1, "ticket_type_id": 2, "quantity": 5000, "payment_method": "Credit Card"}
print(f"  POST /purchase {json.dumps(body)}")
status, payload, ms = call("POST", "/purchase", body)
detail = payload.get("detail", payload)
print(f"  -> {status}: {RED}{detail}{END}")
print("  (the stored procedure rolled back, so nothing was written)")

print(f"\n{BOLD}Demo complete.{END}\n")
