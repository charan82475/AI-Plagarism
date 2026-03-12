# Vector Search

## Current State

Document sentence embeddings are stored in `document_embeddings`.

Similarity search is implemented in `backend/app/services/similarity_service.py`.

Current behavior:

- loads stored sentence embeddings for one document
- compares them against embeddings from other documents owned by the same user
- uses cosine similarity
- returns ranked similar documents

## Providers

Configured through:

- `VECTOR_INDEX_PROVIDER=local`
- `VECTOR_INDEX_PROVIDER=faiss`

Current implementation:

- `local` uses SQLAlchemy plus in-process cosine comparison
- `faiss` is reserved behind the same interface and currently falls back to local behavior

## Why This Matters

This is the base for:

- student-to-student similarity
- classroom clustering
- internal plagiarism checks across prior submissions
- future semantic document retrieval

## Recommended Upgrade Path

1. add FAISS-backed index building from stored embeddings
2. move large-scale search to pgvector or FAISS
3. add class-level and assignment-level filters
4. surface pairwise overlap reports for teachers
