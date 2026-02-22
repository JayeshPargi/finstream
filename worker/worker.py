import asyncio
import json
from sqlalchemy.exc import IntegrityError

from app.db.database import AsyncSessionLocal
from app.db.models import Transaction
from app.queue.redis_client import redis_client, QUEUE_NAME

from prometheus_client import Counter, Gauge, start_http_server


# Metrics

transactions_pulled_total = Counter(
    "finstream_worker_transactions_pulled_total",
    "Total transactions pulled from Redis queue by worker",
)

transactions_inserted_total = Counter(
    "finstream_worker_transactions_inserted_total",
    "Total transactions inserted into Postgres by worker",
)

duplicates_ignored_total = Counter(
    "finstream_worker_duplicates_ignored_total",
    "Total duplicate transactions ignored by worker",
)

queue_depth_gauge = Gauge(
    "finstream_worker_queue_depth",
    "Current Redis queue depth (measured by worker)",
)

last_batch_size_gauge = Gauge(
    "finstream_worker_last_batch_size",
    "Size of last processed batch",
)

last_inserted_gauge = Gauge(
    "finstream_worker_last_inserted",
    "Inserted rows in last batch",
)


# Config

BATCH_SIZE = 100
SLEEP_SECONDS = 0.2



# Redis helpers (sync client)

def redis_lpop(name: str):
    return redis_client.lpop(name)


def redis_llen(name: str) -> int:
    return int(redis_client.llen(name))



# Worker loop

async def worker_loop():
    print("🚀 Worker started...")

    while True:
        batch = []

        # Pull batch from Redis (SYNC calls)
        for _ in range(BATCH_SIZE):
            item = redis_lpop(QUEUE_NAME)
            if not item:
                break

            # redis-py may return bytes
            if isinstance(item, (bytes, bytearray)):
                item = item.decode("utf-8")

            transactions_pulled_total.inc()
            batch.append(json.loads(item))

        if not batch:
            await asyncio.sleep(SLEEP_SECONDS)
            continue

        last_batch_size_gauge.set(len(batch))

        inserted_count = 0

        # Insert into Postgres (ASYNC session)
        async with AsyncSessionLocal() as db:
            for data in batch:
                tx = Transaction(**data)
                try:
                    db.add(tx)
                    await db.commit()
                    inserted_count += 1
                    transactions_inserted_total.inc()
                except IntegrityError:
                    await db.rollback()
                    duplicates_ignored_total.inc()

        last_inserted_gauge.set(inserted_count)

        # Update queue depth metric (SYNC)
        queue_depth_gauge.set(redis_llen(QUEUE_NAME))



# Entrypoint

if __name__ == "__main__":
    start_http_server(9001, addr="0.0.0.0")
    print("📈 Worker metrics exposed at http://127.0.0.1:9001/metrics")

    asyncio.run(worker_loop())