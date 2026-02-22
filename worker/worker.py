import os
import asyncio
import json

from sqlalchemy.exc import IntegrityError
from prometheus_client import Counter, Gauge, start_http_server

from app.db.database import AsyncSessionLocal
from app.db.models import TransactionRecord
from app.queue.redis_client import redis_client

QUEUE_NAME = os.getenv("REDIS_QUEUE", "transactions_queue")
BATCH_SIZE = int(os.getenv("WORKER_BATCH_SIZE", "100"))
SLEEP_SECONDS = float(os.getenv("WORKER_SLEEP_SECONDS", "0.2"))
WORKER_METRICS_PORT = int(os.getenv("WORKER_METRICS_PORT", "8001"))

# Prometheus metrics
WORKER_BATCHES_TOTAL = Counter("worker_batches_total", "Total batches processed")
WORKER_ROWS_INSERTED_TOTAL = Counter("worker_rows_inserted_total", "Total rows inserted")
WORKER_DUPLICATES_TOTAL = Counter("worker_duplicates_total", "Total duplicates skipped")
WORKER_ERRORS_TOTAL = Counter("worker_errors_total", "Total worker errors")
WORKER_QUEUE_DEPTH = Gauge("worker_queue_depth", "Current Redis queue depth", ["queue"])


async def process_batch(items: list[str]):
    async with AsyncSessionLocal() as session:
        # Fast path: add all + one commit
        for raw in items:
            tx = json.loads(raw)
            session.add(
                TransactionRecord(
                    transaction_id=tx["transaction_id"],
                    symbol=tx["symbol"],
                    price=tx["price"],
                    quantity=tx["quantity"],
                    timestamp=tx["timestamp"],
                )
            )

        try:
            await session.commit()
            WORKER_ROWS_INSERTED_TOTAL.inc(len(items))
            return
        except IntegrityError:
            await session.rollback()

        # Slow path: commit per-row to skip duplicates
        inserted = 0
        for raw in items:
            tx = json.loads(raw)
            session.add(
                TransactionRecord(
                    transaction_id=tx["transaction_id"],
                    symbol=tx["symbol"],
                    price=tx["price"],
                    quantity=tx["quantity"],
                    timestamp=tx["timestamp"],
                )
            )
            try:
                await session.commit()
                inserted += 1
            except IntegrityError:
                WORKER_DUPLICATES_TOTAL.inc()
                await session.rollback()

        WORKER_ROWS_INSERTED_TOTAL.inc(inserted)


async def worker_loop():
    print(f"[worker] queue={QUEUE_NAME} | metrics_port={WORKER_METRICS_PORT}")

    while True:
        try:
            # observe queue depth
            depth = await redis_client.llen(QUEUE_NAME)
            WORKER_QUEUE_DEPTH.labels(queue=QUEUE_NAME).set(depth)

            # fetch up to BATCH_SIZE items
            items = []
            for _ in range(BATCH_SIZE):
                item = await redis_client.lpop(QUEUE_NAME)
                if item is None:
                    break
                items.append(item)

            if items:
                await process_batch(items)
                WORKER_BATCHES_TOTAL.inc()
                print(f"[worker] processed batch size={len(items)}")
            else:
                await asyncio.sleep(SLEEP_SECONDS)

        except Exception as e:
            WORKER_ERRORS_TOTAL.inc()
            print(f"[worker] error: {e}")
            await asyncio.sleep(1)


def main():
    # Prometheus metrics endpoint for worker
    start_http_server(WORKER_METRICS_PORT)
    asyncio.run(worker_loop())


if __name__ == "__main__":
    main()