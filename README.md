# Vector DB Manager (Qdrant Adapter)

This project implements a small **Python adapter around Qdrant** to manage collections, points, similarity search, and backup/restore operations, along with a simple performance benchmark.

---

## Prerequisites

* Python **3.10+**
* **Docker** and **Docker Compose**
* **Qdrant Docker image** (pulled automatically via `docker-compose`)

---

## Running Qdrant with Docker

Start Qdrant locally:

```bash
docker-compose up -d
```

Qdrant will be available at:

```
http://localhost:6333
```

To stop Qdrant:

```bash
docker-compose down
```

---

## Python Environment Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
```

Windows (PowerShell):

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configuration (Qdrant host and port) is read from:

```
src/config/settings.py
```

---

## VectorDBManager Capabilities

The core adapter is implemented in:

```
src/vector_db_manager.py
```

Class name: **`VectorDBManager`** (built on top of `qdrant-client`).

---

### Collection Management

* `create_collection(name, vector_size, distance)`

  * Supported distances: `cosine`, `dot`, `euclidean`
* `list_collections()`
* `get_collection_info(name)`
* `delete_collection(name)`

---

### Point Operations

* `upsert_point(collection, record)` – insert or update a single vector
* `upsert_points_batch(collection, records)` – batch insert/update
* `get_point_by_id(collection, point_id)` – retrieve vector, id, and payload
* `delete_points(collection, ids)` – delete points by ID list
* `delete_by_document_id(collection, document_id)` – delete using metadata filter

---

### Similarity Search

* `search(collection, query_vector, top_k=5, document_id=None, source=None)`
* Supports metadata filtering using Qdrant filters:

  * `document_id`
  * `source`

Metadata schema is defined using **Pydantic models** in:

```
src/models.py
```

---

## Demo Tests

### `test_search.py`

Demonstrates basic usage:

* Creates a test collection
* Inserts a small batch of demo points
* Executes a similarity search
* Prints scored results

Run the demo:

```bash
.venv\Scripts\python.exe test_search.py
```

Expected output:

* Confirmation of inserted batch
* Search results with payload fields such as:

  * `document_id`
  * `source`
  * `tags`

---

## Backups: Snapshots vs JSONL Export

### Qdrant Snapshots (Server-Side Backup)

Wrapper scripts around Qdrant’s native snapshot API:

* `backup_collection.py <collection_name>`

  * Creates a snapshot for the specified collection
* `list_snapshots.py <collection_name>`

  * Lists available snapshots for the collection

Example:

```bash
.venv\Scripts\python.exe backup_collection.py test_search
.venv\Scripts\python.exe list_snapshots.py test_search
```

Snapshots are stored inside the container at:

```
/qdrant/storage/snapshots/<collection>/
```

---

### JSONL Export (Logical Backup)

Portable logical backup using JSON Lines format:

* `export_collection.py`

  * Uses Qdrant `scroll` API to iterate through all points
  * Writes one JSON object per line with:

    * `id`
    * `vector`
    * `payload`

Usage:

```bash
.venv\Scripts\python.exe export_collection.py test_search backup_test_search.jsonl
```

---

### JSONL Import (Restore)

Restore data into a compatible collection:

* `create_collection.py`

  * Creates or recreates a collection with a given vector size and distance
* `import_collection.py`

  * Reads JSONL backup
  * Builds `PointStruct` objects
  * Upserts points in batches

Example restore flow:

```bash
.venv\Scripts\python.exe create_collection.py test_search_copy
.venv\Scripts\python.exe import_collection.py test_search_copy backup_test_search.jsonl
```

Result:

* `test_search_copy` contains the same data as `test_search`
* Demo dataset includes **3 points**

---

## Benchmark

### Insert Performance Benchmark

Script:

```
benchmark_insert.py
```

Benchmark details:

* Creates collection: `benchmark_collection`
* Vector size: **128 dimensions**
* Inserts **10,000 random vectors** in batches
* Measures:

  * Total insert time
  * Points per second

Run benchmark:

```bash
.venv\Scripts\python.exe benchmark_insert.py
```

Example output:

```
Benchmark: inserting 10000 points (dim=128) into 'benchmark_collection'
Inserted 10000 points in 1.66 seconds (~6012.3 points/sec)
```

Note:

* This is a **rough local benchmark**
* Not intended as a full performance comparison

---

## Project Structure (High Level)

```
├── docker-compose.yml          # Qdrant service definition
├── src/
│   ├── config/settings.py      # Qdrant host/port configuration
│   ├── models.py               # Pydantic metadata models
│   └── vector_db_manager.py    # Qdrant adapter implementation
├── test_search.py              # Insert + search demo
├── backup_collection.py        # Create collection snapshot
├── list_snapshots.py           # List snapshots
├── export_collection.py        # JSONL export
├── import_collection.py        # JSONL import
├── create_collection.py        # Collection creation helper
└── benchmark_insert.py         # Insert performance benchmark
```

---

## Notes and Limitations

* Snapshot restore is environment-dependent and typically uses Qdrant’s native restore API
* This project focuses on **portable JSONL export/import** for logical backups
* Benchmark runs on a single local Qdrant instance
* Production performance depends on:

  * Hardware
  * Sharding configuration
  * Qdrant tuning and indexing settings
