import time
from statistics import mean

from app.services.event_service import get_event
from redis_store.event_cache import invalidate_event_cache


EVENT_ID = 101
ITERATIONS = 30

uncached_times = []
cached_times = []

print("The Crowd Hub - Cache Performance Experiment")
print(f"Event ID: {EVENT_ID}")
print(f"Iterations: {ITERATIONS}")

for i in range(ITERATIONS):
    invalidate_event_cache(EVENT_ID)

    start = time.perf_counter()
    event = get_event(EVENT_ID)
    end = time.perf_counter()

    if event is None:
        raise RuntimeError("Event not found")

    uncached_times.append((end - start) * 1000)

    start = time.perf_counter()
    event = get_event(EVENT_ID)
    end = time.perf_counter()

    cached_times.append((end - start) * 1000)

avg_uncached = mean(uncached_times)
avg_cached = mean(cached_times)

speedup = avg_uncached / avg_cached
improvement = (1 - avg_cached / avg_uncached) * 100

print("\nPerformance Results")
print("-" * 45)
print(f"Average uncached time: {avg_uncached:.4f} ms")
print(f"Average cached time:   {avg_cached:.4f} ms")
print(f"Speedup:               {speedup:.2f}x")
print(f"Latency reduction:     {improvement:.2f}%")
print("-" * 45)