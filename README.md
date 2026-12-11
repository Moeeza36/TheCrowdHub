# The Crowd Hub

## Project Overview

The Crowd Hub is an event management and ticket purchasing platform that integrates MySQL, MongoDB, and Redis. The project demonstrates how different database technologies can work together to support data management, transaction consistency, and application performance.

## Technologies Used

- Python
- FastAPI
- MySQL 8.4
- MongoDB 8.0
- Redis 7.4
- Docker and Docker Compose
- Git and GitHub

## Database Architecture

### MySQL

Stores structured data, including users, venues, events, ticket types, orders, order items, and payments. Transactions and row-level locking are used to maintain data consistency and prevent ticket overselling.

### MongoDB

Stores flexible event content, including descriptions, performers, genres, tags, and customer reviews.

### Redis

Provides event caching, trending event rankings, cache expiration, and cache invalidation following successful ticket purchases. Cached events use a 60-second TTL.

## Project Structure

- `app/` — FastAPI application, routes, and services
- `diagrams/` — System architecture diagram and ER diagram (PNG images and their Graphviz `.dot` sources)
- `experiments/` — Performance and concurrency experiments
- `mongodb/` — MongoDB sample data and queries
- `mysql/` — Relational schema, sample data, queries, and transactions
- `redis_store/` — Caching and trending event functionality
- `tests/` — Database connection and Redis tests

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/Moeeza36/TheCrowdHub.git
cd TheCrowdHub
```

Create a Python virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Create the environment configuration:

```powershell
Copy-Item .env.example .env
```

Replace the placeholder passwords in `.env` with your own database passwords.

Start the database containers:

```bash
docker compose up -d
```

Initialize MySQL using the schema, sample data, and transaction scripts in the `mysql/` directory. Initialize MongoDB using the sample data script in the `mongodb/` directory.

Start the FastAPI application:

```bash
python -m uvicorn app.main:app --reload
```

Open the web interface at:

http://127.0.0.1:8000/

The **Events** tab lists the events, shows whether each event page came from the Redis cache or from MySQL and MongoDB (with the load time), and lets you buy tickets. The **Queries** tab runs every query in `mysql/queries.sql` and `mongodb/queries.js`, plus the Redis trending and cache lookups, and shows the code next to its results.

The interactive API documentation is at:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Web interface |
| GET | /events | List all events |
| GET | /events/{event_id} | Retrieve event details, with cache source and load time |
| GET | /trending | Retrieve the top 10 trending events |
| POST | /purchase | Purchase event tickets |
| GET | /customers | List customers |
| GET | /queries | List the project's SQL, MongoDB and Redis queries |
| GET | /queries/{query_id} | Run one query (for example `sql-3` or `mongo-4`) |

## Experimental Results

### Redis Cache Performance

The cache performance experiment retrieved event 101 30 times in each mode, after 3 uncounted warm-up runs:

- **Database:** two MySQL queries and one MongoDB query, combined in Python, with no Redis involved.
- **Redis:** a single cache hit on `event:101:cache`.

The experiment does not change trending scores.

| Metric | Database (MySQL + MongoDB) | Redis |
|---|---:|---:|
| Minimum | 25.44 ms | 0.66 ms |
| Maximum | 31.40 ms | 1.52 ms |
| Average | 27.85 ms | 0.90 ms |
| Median | 27.81 ms | 0.86 ms |

Redis returned the event about 31 times faster on average. The tests ran on a Linux machine, with all three databases in Docker.

Run the experiment:

```bash
python -m experiments.cache_performance
```

The script prints the table above and saves a chart (`cache_performance_chart.png`) and the raw times for every run (`cache_performance_runs.csv`) to `experiments/results/`.

### Concurrent Ticket Purchases

The concurrency experiment tested 20 simultaneous purchase requests against an inventory of 10 tickets.

| Metric | Result |
|---|---:|
| Initial ticket inventory | 10 |
| Concurrent requests | 20 |
| Successful purchases | 10 |
| Rejected purchases | 10 |
| Unexpected errors | 0 |
| Tickets sold | 10 |
| Remaining inventory | 0 |
| Execution time | 0.6045 seconds |
| Overselling detected | No |
| Experiment status | PASSED |

The experiment demonstrated that MySQL transactions and row-level locking prevented ticket overselling under the tested conditions.

Run the experiment:

```bash
python -m experiments.concurrent_purchases
```

After verifying the experimental records, review and run the cleanup script to remove the designated test data:

```bash
python -m experiments.cleanup_test_data
```

## Conclusion

The Crowd Hub demonstrates the benefits of combining relational, document-oriented, and in-memory databases within a single application. MySQL maintains transaction consistency, MongoDB provides flexible content storage, and Redis improves retrieval performance. The experimental results demonstrate improved response times and successful inventory management during concurrent ticket purchases.