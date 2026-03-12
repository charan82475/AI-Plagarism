# Architecture

## Services

- Frontend: Next.js app router
- Backend: FastAPI REST API
- Data: PostgreSQL, Redis, pgvector or FAISS
- Storage: S3-compatible object storage

## Request Flow

1. User submits text or file.
2. JWT-authenticated API validates the current user.
3. API creates a persisted scan job.
4. Scan service processes the job, computes AI score and plagiarism matches, and stores results.
5. Dashboard can poll job status and render completed results.

## Current Scaffold Constraints

- Persistence uses SQLAlchemy with local SQLite or PostgreSQL via `DATABASE_URL`.
- Schema management uses Alembic migrations from `backend/alembic/versions/`.
- Auth uses JWT bearer tokens stored by the frontend in local storage.
- Scan execution uses a persisted job model but is still processed inline from the API.
- Embeddings are stored as JSON text, not yet in pgvector or FAISS.
- Similarity search is available through a local vector-style comparison service over stored embeddings.
- Classroom entities support assignment-level submission grouping and pairwise similarity analysis.
- Billing is stubbed.
- Reports return JSON metadata instead of PDFs.
