# 🚀 FinStream — Real-Time FinTech Data Pipeline

High-throughput real-time transaction pipeline built with **FastAPI, Redis, PostgreSQL, and Prometheus/Grafana**, capable of processing **~850 transactions/sec** with micro-batch persistence and full observability.

---

## 📌 Overview

FinStream simulates a production-grade financial transaction ingestion system.
The pipeline is designed to handle high concurrency, maintain low latency, and provide full system visibility.

**Key goals:**

* High-throughput async ingestion
* Reliable buffering with backpressure handling
* Efficient batched database writes
* Idempotent processing
* Production-style monitoring

---

## 🏗️ Architecture
## 🏗️ System Architecture

![FinStream Architecture](docs/architecture.png)

Clients (Locust Load Test)
        │
        ▼
FastAPI (Async Ingestion)
        │
        ▼
Redis Queue (Buffer)
        │
        ▼
Async Worker (Micro-batching)
        │
        ▼
PostgreSQL (Persistent Storage)
        │
        ▼
Prometheus → Grafana (Observability)
```

---

## ⚡ Key Features

* 🚀 **Async FastAPI ingestion**
* 📦 **Redis-backed buffering**
* 🔁 **Idempotent transaction processing**
* 📊 **Micro-batch database writes (~200/batch)**
* 📈 **Prometheus metrics instrumentation**
* 📉 **Grafana real-time dashboards**
* 🐳 **Dockerized infrastructure**
* 🧪 **Load tested with Locust (~850 req/sec)**

---

## 📊 Performance

| Metric            | Value         |
| ----------------- | ------------- |
| Peak Throughput   | ~850 req/sec  |
| Worker Batch Size | ~200          |
| Queue Backlog     | Near zero     |
| Failure Rate      | 0% under load |

---

## 🧠 System Design Highlights

### ✅ Asynchronous Ingestion

FastAPI async endpoints allow high concurrency without thread blocking.

### ✅ Backpressure Handling

Redis queue absorbs traffic spikes and smooths downstream load.

### ✅ Micro-batching

Worker groups transactions into batches to significantly improve PostgreSQL write throughput.

### ✅ Idempotency

Duplicate transaction protection using unique constraints ensures safe reprocessing.

### ✅ Observability First

Prometheus metrics expose:

* ingestion rate
* worker throughput
* queue depth
* batch size
* duplicate handling

---

## 🛠️ Tech Stack

**Language**

* Python 3.11+

**Backend**

* FastAPI
* AsyncIO
* SQLAlchemy (async)

**Data Layer**

* PostgreSQL
* Redis

**Observability**

* Prometheus
* Grafana

**DevOps**

* Docker
* Docker Compose
* Locust (load testing)

---

## 🚀 Getting Started

### 1️⃣ Clone the repo

```bash
git clone <your-repo-url>
cd FinStream
```

---

### 2️⃣ Create virtual environment

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
```

---

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Start infrastructure

```bash
docker compose up -d
```

This starts:

* PostgreSQL
* Redis
* Prometheus
* Grafana

---

### 5️⃣ Run the API

```bash
uvicorn app.main:app --reload
```

API docs:

👉 http://127.0.0.1:8000/docs

---

### 6️⃣ Run the worker

```bash
python consumer/worker.py
```

Worker metrics:

👉 http://127.0.0.1:9001/metrics

---

### 7️⃣ Run load test (optional)

```bash
locust -f tests/locustfile.py
```

Open:

👉 http://localhost:8089

Recommended test:

* Users: 200
* Spawn rate: 20

---

### 8️⃣ View dashboards

**Prometheus**

👉 http://localhost:9090

**Grafana**

👉 http://localhost:3000
(default login: admin / admin)

---

## 📈 Important Metrics

* `finstream_api_transactions_queued_total`
* `finstream_worker_transactions_inserted_total`
* `finstream_worker_queue_depth`
* `finstream_worker_last_batch_size`
* `finstream_worker_duplicates_ignored_total`

---

## 🧪 Future Improvements

* Kafka integration for large-scale streaming
* Horizontal worker autoscaling
* Dead-letter queue
* Alertmanager integration
* Cloud deployment (AWS/GCP)
* Schema registry & validation

---

## 👨‍💻 Author

**Jayesh Pargi**

---

## ⭐ Why This Project Matters

This project demonstrates real-world data engineering concepts:

* streaming ingestion
* backpressure management
* batching strategies
* idempotent processing
* production observability
* load validation

---

⭐ If you found this useful, consider giving the repo a star!
