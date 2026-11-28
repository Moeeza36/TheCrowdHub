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

Provides event caching, trending event rankings, cache expiration, and cache invalidation following successful ticket purchases.

## Project Structure

- `app/` — FastAPI application, routes, and services
- `diagrams/` — Database architecture and ER diagram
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

Access the interactive API documentation at:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /events/{event_id} | Retrieve event details |
| GET | /trending | Retrieve trending events |
| POST | /purchase | Purchase event tickets |

## Experimental Results

### Redis Cache Performance

The cache performance experiment was conducted using event ID 101 over 30 iterations.

| Metric | Result |
|---|---:|
| Average uncached response time | 115.2167 ms |
| Average cached response time | 15.9589 ms |
| Performance speedup | 7.22x |
| Latency reduction | 86.15% |

The results demonstrate that Redis caching reduced event retrieval latency in the local testing environment.

Run the experiment:

```bash
python -m experiments.cache_performance
```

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