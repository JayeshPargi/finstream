from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import json


from app.db.database import engine, Base, get_db
from app.db.models import Transaction
from app.schemas.schemas import TransactionCreate
from app.queue.redis_client import redis_client, QUEUE_NAME


from prometheus_client import Counter, Gauge, generate_latest
from fastapi.responses import Response

app = FastAPI(title="FinStream - FinTech Data Pipeline")


# Prometheus Metrics

transactions_queued_total = Counter(
    "finstream_api_transactions_queued_total",
    "Total transactions accepted by API and pushed to Redis",
)

queue_depth_gauge = Gauge(
    "finstream_api_queue_depth",
    "Current Redis queue depth (measured by API)",
)


# Startup

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# Health

@app.get("/")
async def root():
    return {"message": "FinStream API is running"}



# Metrics endpoint

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")



# Create transaction (enqueue)

@app.post("/transactions")
async def create_transaction(
    transaction: TransactionCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Accept transaction → push to Redis queue.
    Worker will persist.
    """

    # Fraud logic
    is_fraud = (
        transaction.amount > 50000
        or transaction.user_id % 13 == 0
        or (
            transaction.payment_method == "net_banking"
            and transaction.amount > 30000
        )
    )

    payload = {
        "transaction_id": transaction.transaction_id,
        "user_id": transaction.user_id,
        "amount": transaction.amount,
        "merchant": transaction.merchant,
        "location": transaction.location,
        "payment_method": transaction.payment_method,
        "is_fraud": is_fraud,
    }

    #Push to Redis queue
    redis_client.rpush(QUEUE_NAME, json.dumps(payload))
    depth = redis_client.llen(QUEUE_NAME)

    #Metrics
    transactions_queued_total.inc()
    depth = await redis_client.llen(QUEUE_NAME)
    queue_depth_gauge.set(depth)

    return {"status": "queued"}



# Debug endpoint

@app.get("/transactions")
async def get_transactions(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Transaction))
    return result.scalars().all()