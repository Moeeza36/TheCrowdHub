import csv
import time
from pathlib import Path
from statistics import mean, median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from app.services.event_service import load_event_from_databases
from redis_store.event_cache import (
    cache_event,
    get_cached_event,
    invalidate_event_cache
)


EVENT_ID = 101
RUNS = 30
WARMUP_RUNS = 3

RESULTS_DIR = Path(__file__).resolve().parent / "results"


def time_ms(func):
    start = time.perf_counter()
    result = func()
    elapsed = (time.perf_counter() - start) * 1000
    return elapsed, result


def summarize(times):
    return {
        "Minimum": min(times),
        "Maximum": max(times),
        "Average": mean(times),
        "Median": median(times)
    }


def run_database_experiment():
    for _ in range(WARMUP_RUNS):
        load_event_from_databases(EVENT_ID)

    times = []
    for _ in range(RUNS):
        elapsed, event = time_ms(
            lambda: load_event_from_databases(EVENT_ID)
        )
        if event is None:
            raise RuntimeError(f"Event {EVENT_ID} not found")
        times.append(elapsed)
    return times


def run_redis_experiment():
    invalidate_event_cache(EVENT_ID)
    cache_event(EVENT_ID, load_event_from_databases(EVENT_ID))

    for _ in range(WARMUP_RUNS):
        get_cached_event(EVENT_ID)

    times = []
    for _ in range(RUNS):
        elapsed, event = time_ms(lambda: get_cached_event(EVENT_ID))
        if event is None:
            raise RuntimeError("Cache expired during the experiment")
        times.append(elapsed)

    invalidate_event_cache(EVENT_ID)
    return times


def save_raw_times(db_times, redis_times):
    path = RESULTS_DIR / "cache_performance_runs.csv"
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["run", "database_ms", "redis_ms"])
        for i, (db, rd) in enumerate(zip(db_times, redis_times), 1):
            writer.writerow([i, round(db, 4), round(rd, 4)])
    return path


def save_chart(db_stats, redis_stats):
    metrics = list(db_stats.keys())
    x = range(len(metrics))
    width = 0.38

    fig, ax = plt.subplots(figsize=(8, 5))
    db_bars = ax.bar(
        [i - width / 2 for i in x],
        [db_stats[m] for m in metrics],
        width, label="Database (MySQL + MongoDB)", color="#d9822b"
    )
    redis_bars = ax.bar(
        [i + width / 2 for i in x],
        [redis_stats[m] for m in metrics],
        width, label="Redis cache", color="#2b6cb0"
    )

    ax.bar_label(db_bars, fmt="%.2f", padding=2)
    ax.bar_label(redis_bars, fmt="%.2f", padding=2)
    ax.set_xticks(list(x))
    ax.set_xticklabels(metrics)
    ax.set_ylabel("Response time (ms)")
    ax.set_title(
        f"Event {EVENT_ID} retrieval time over {RUNS} runs: "
        "database vs. Redis cache"
    )
    ax.legend()
    fig.tight_layout()

    path = RESULTS_DIR / "cache_performance_chart.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def main():
    RESULTS_DIR.mkdir(exist_ok=True)

    print("The Crowd Hub - Cache Performance Experiment")
    print(f"Event ID: {EVENT_ID}")
    print(f"Runs per experiment: {RUNS} (after {WARMUP_RUNS} warm-up runs)")

    db_times = run_database_experiment()
    redis_times = run_redis_experiment()

    db_stats = summarize(db_times)
    redis_stats = summarize(redis_times)

    print()
    print(f"{'Metric':<10}{'Database':>14}{'Redis':>14}")
    print("-" * 38)
    for metric in db_stats:
        print(
            f"{metric:<10}"
            f"{db_stats[metric]:>11.2f} ms"
            f"{redis_stats[metric]:>11.2f} ms"
        )
    print("-" * 38)
    print(
        f"Average speedup: "
        f"{db_stats['Average'] / redis_stats['Average']:.1f}x faster with Redis"
    )

    csv_path = save_raw_times(db_times, redis_times)
    chart_path = save_chart(db_stats, redis_stats)
    print(f"\nRaw times saved to: {csv_path}")
    print(f"Chart saved to:     {chart_path}")


if __name__ == "__main__":
    main()
