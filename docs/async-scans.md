# Async Scans

## Current Flow

The API now uses persisted scan jobs.

Request pattern:

1. `POST /api/v1/scans` creates a `scan_jobs` row with status `queued`
2. `POST /api/v1/scans/jobs/{job_id}/process` processes the job and stores the result
3. `GET /api/v1/scans/jobs/{job_id}` returns status metadata

The frontend currently creates and then processes the job immediately. This preserves a future-safe API contract while keeping the UX simple.

## Queue Providers

### Local

- `QUEUE_PROVIDER=local`
- jobs are stored persistently
- processing can still be triggered directly through the API

### Redis

- `QUEUE_PROVIDER=redis`
- `POST /api/v1/scans` enqueues a background job through RQ
- run `python worker.py` from `backend/` to process queued jobs

## Why This Exists

Transformer inference, embedding generation, and report generation can become too slow for a single request cycle.

Persisted jobs make it possible to add:

- worker queues
- retries
- progress reporting
- webhooks
- batch classroom scans

The same pattern is now used for assignment similarity analysis jobs.

## Vector-Ready Storage

The backend now stores sentence embeddings in `document_embeddings`.

Current implementation:

- embeddings are saved as JSON text
- intended as a bridge to pgvector or FAISS later

Recommended upgrade path:

1. move embeddings to pgvector or FAISS
2. run job execution through Redis workers by default
3. add nearest-neighbor lookups across prior documents
4. add classroom similarity clustering
