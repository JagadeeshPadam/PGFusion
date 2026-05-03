# 🚀 PGFusion: The Unified Postgres Data Layer

**PGFusion** is a production-ready, modular, and fully asynchronous Python backend system that uses **PostgreSQL as a unified multi-model database layer**.

It completely eliminates the need for maintaining complex, disparate infrastructure by using PostgreSQL to replace:
- **MongoDB** (using `JSONB` for schema-less document storage).
- **Vector Databases like Pinecone/Milvus** (using the `pgvector` extension and `IVFFlat` indexes).
- **Redis** (using a key-value relational table with B-Tree indexes and TTL expiry logic).

---

## 🏗 Architecture Overview

The system is built with a clean, senior-level architectural design leveraging `asyncio`, `FastAPI`, and `asyncpg` for maximum throughput and non-blocking IO. 

### Modules
PGFusion is broken down into strictly independent, injectable modules:

1. **`db_module/`**: Contains the connection pooler and a `BaseRepository` that handles transaction blocks and connection retry logic.
2. **`document_module/`**: Replaces MongoDB. Provides CRUD over `JSONB` documents indexed via `GIN` for fast key-value lookups inside the JSON tree.
3. **`vector_module/`**: Replaces dedicated Vector DBs. Uses `pgvector` to store embeddings and performs fast cosine/L2 similarity searches using `IVFFlat` indexing.
4. **`cache_module/`**: Replaces Redis. Stores dictionary payloads as JSON strings alongside a Time-To-Live (`expires_at`) column, utilizing a standard B-Tree index for extremely fast background cleanup.
5. **`service_module/`**: The unified orchestration layer. It wraps multiple repositories together, enforces business logic, and handles cache-invalidation safely.
6. **`api_module/`**: The presentation layer providing FastAPI endpoints.
7. **`utils_module/`**: Centralized configurations (`pydantic-settings`), logging, and error handling.

---

## 🛠 Prerequisites

To run this project, you need:
- **Docker & Docker Compose**
- **Python 3.10+** (System is tested on Python 3.14 / macOS)

---

## 🚀 Quickstart Guide

### 1. Start the Database
Spin up the `pgvector`-enabled PostgreSQL instance. This uses the `ankane/pgvector` Docker image and automatically runs the `migrations/001_initial_schema.sql` on startup.

```bash
docker compose up -d
```

### 2. Setup the Python Environment
Create a virtual environment and install the dependencies:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the End-to-End Validation
The project includes an integration script that functionally tests the Document Store, the Vector Store, and the Cache TTL logic all in one go.

```bash
python test_pgfusion.py
```
**Expected Output:**
```text
🚀 Testing PGFusion System (Async Mode)...

✅ Document Inserted: [{'id': '...', 'data': {'name': 'Jagadeesh', 'role': 'Engineer'}}]
✅ Vector Search: [{'id': '...', 'text_content': 'AI is powerful', 'similarity': 1.0}]
✅ Cache Value: {'data': 'cached'}
✅ Cache Expiry Handling: 'user_2' is None

🎉 PGFusion FULLY WORKING
```

### 4. Run the FastAPI Server
If you want to run the REST API to interact with the service:

```bash
uvicorn api_module.main:app --reload
```
You can then visit `http://127.0.0.1:8000/docs` to see the interactive Swagger UI.

---

## 🧠 Deep Dive: How the DB Replaces Everything

### 1. The MongoDB Replacement (`document_module`)
Using PostgreSQL's native `JSONB` data type, we store schemaless documents. 
**Why it works:** `JSONB` is stored in a decomposed binary format, meaning Postgres doesn't have to parse it at runtime. We attach a `GIN` (Generalized Inverted Index) to this column, making queries across arbitrary nested JSON keys as fast as native MongoDB.

### 2. The Vector DB Replacement (`vector_module`)
By utilizing the open-source `pgvector` extension, we add a new `VECTOR(dim)` data type to our schema.
**Why it works:** Rather than just scanning sequentially, we generate an `IVFFlat` (Inverted File Flat) index on the vector column using `vector_cosine_ops`. This clusters vectors in the database, allowing Postgres to rapidly calculate Cosine Distances (`<=>`) without searching the entire table space. 

### 3. The Redis Replacement (`cache_module`)
We use a relational table with `key`, `value` (JSON), and `expires_at` columns.
**Why it works:** When a cache TTL is provided, we calculate the expiry datetime using timezone-aware UTC logic. The `get()` query explicitly filters `WHERE expires_at > NOW()`. A dedicated B-Tree index on the `expires_at` column ensures that looking up valid keys, and bulk-deleting expired keys, happens in milliseconds.

---

## 📁 Directory Structure

```text
PGFusion/
├── docker-compose.yml              # Spins up Postgres + pgvector
├── requirements.txt                # Python dependencies
├── test_pgfusion.py                # Async E2E validation script
├── migrations/
│   └── 001_initial_schema.sql      # DB Schema + Indexes
├── utils_module/
│   ├── config.py                   # Pydantic Settings
│   ├── errors.py                   # Custom Exception Handling
│   └── logger.py                   # Centralized Async Logger
├── db_module/
│   ├── connection.py               # asyncpg Connection Pooling
│   └── repository.py               # Base Repository (Transactions & Retries)
├── document_module/
│   └── doc_store.py                # JSONB CRUD
├── vector_module/
│   └── vector_store.py             # pgvector Cosine Search
├── cache_module/
│   └── cache.py                    # Key-Value TTL Store
├── service_module/
│   └── unified_service.py          # Business Logic & Orchestration
└── api_module/
    ├── main.py                     # FastAPI App Entrypoint
    └── routers.py                  # API Endpoints
```
