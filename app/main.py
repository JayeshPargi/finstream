import os
import time
from fastapi import FastAPI, HTTPException, Request, Response
from pydantic import BaseModel
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from app.queue.redis_client import redis_client
from monitoring.metrics import (
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    TX_QUEUED_TOTAL,
)

QUEUE_NAME = os.getenv("REDIS_QUEUE", "transactions_queue")

app = FastAPI(
    title="FinStream API",
    version="1.0.0",
    description="High-throughput transaction ingestion service",
)

class Transaction(BaseModel):
    transaction_id: str
    symbol: str
    price: float
    quantity: int
    timestamp: str


# ---------- Metrics middleware ----------
@app.middleware("http")
async def prometheus_middleware(request: Request, call_next):
    # Don't measure the metrics endpoint itself
    if request.url.path == "/metrics":
        return await call_next(request)

    start = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        duration = time.perf_counter() - start
        path = request.url.path
        method = request.method
        HTTP_REQUEST_DURATION_SECONDS.labels(method=method, path=path).observe(duration)
        HTTP_REQUESTS_TOTAL.labels(method=method, path=path, status=str(status_code)).inc()


# ---------- Startup / Shutdown ----------
@app.on_event("startup")
async def startup_event():
    try:
        await redis_client.ping()
        print("[api] Redis connection OK")
    except Exception as e:
        print(f"[api] Redis connection FAILED: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    await redis_client.close()


# ---------- Prometheus scrape endpoint ----------
@app.get("/metrics")
async def metrics():
    data = generate_latest()
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)


# ---------- Health ----------
@app.get("/health")
async def health():
    return {"status": "ok"}


# ---------- Ingest ----------
@app.post("/ingest")
async def ingest(tx: Transaction):
    try:
        await redis_client.rpush(QUEUE_NAME, tx.model_dump_json())
        TX_QUEUED_TOTAL.labels(queue=QUEUE_NAME).inc()
        return {"status": "queued", "transaction_id": tx.transaction_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to enqueue transaction: {str(e)}")


# ---------- Queue Depth ----------
@app.get("/queue-depth")
async def queue_depth():
    try:
        depth = await redis_client.llen(QUEUE_NAME)
        return {"queue": QUEUE_NAME, "depth": depth}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch queue depth: {str(e)}")