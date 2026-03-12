# AI Detector + AI Plagiarism SaaS

Full-stack SaaS prototype for AI-generated text detection, source-based plagiarism checks, private document similarity search, and educator classroom workflows.

## Project Summary

This project combines a Next.js frontend and a FastAPI backend to deliver a working AI detector and plagiarism-checking platform with subscription-ready product flows. Users can sign up, run scans, review AI-risk and plagiarism results, inspect matched sources, track scan history, and manage credits through plan-based access. The platform also includes classroom features for educators, including assignment workflows, student submission similarity analysis, and batch-oriented scan infrastructure.

The backend supports transformer-based AI classification, sentence-transformer embeddings for semantic similarity, asynchronous scan jobs, JWT authentication, Alembic migrations, and SQLite-backed persistence for local development. The current implementation is strong as a portfolio-grade SaaS prototype and engineering case study, with clear upgrade paths for production-scale retrieval, billing, and model calibration.

## GitHub Description

AI detector and plagiarism-checker SaaS prototype built with Next.js, FastAPI, transformers, sentence-transformers, async scan jobs, billing flows, and educator-focused document similarity tools.

## Tech Stack

- Frontend: Next.js, React, TypeScript, Tailwind CSS
- Backend: FastAPI, SQLAlchemy, Alembic, JWT auth
- AI/NLP: Hugging Face transformers, sentence-transformers, NumPy
- Data: SQLite for local development, vector-style sentence embeddings, document/source persistence
- Jobs and billing: RQ/Redis-ready queue design, Stripe-style subscription and webhook scaffolding
- Product features: scan history, credit-based usage, classroom workflows, student-to-student similarity checks, admin dashboard

## Structure

- `frontend/`: Next.js marketing site and dashboard
- `backend/`: FastAPI API and service layer
- `ml_models/`: placeholders for training and model assets
- `deployment/`: deployment notes
- `docs/`: product and engineering docs

## Product Scope

The current prototype includes:

- Landing page
- Pricing page
- Login and signup pages
- Dashboard
- AI-risk scoring with transformer-backed classifier support
- Plagiarism checks with live-source retrieval plus trusted fallback matching
- Similar Documents panel backed by semantic embeddings
- SQLite-backed persistence for users, scans, sources, subscriptions, and usage
- JWT login and protected user-specific scan history
- Plan-based billing and credit enforcement
- Classroom and assignment workflows for educators
- Student-to-student similarity analysis
- Admin UI and protected admin endpoints
- Async scan job flow and queue-ready worker architecture
- Report export route placeholder

## Run Locally

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Protected pages:

- `/dashboard`
- `/classrooms`

These pages require a stored auth token and redirect to `/login` when unauthenticated.

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### Backend Tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

### Worker

For Redis-backed background jobs:

```bash
cd backend
python worker.py
```

By default the backend uses the `DATABASE_URL` from `backend/.env.example`. For local development, SQLite is fine:

```bash
DATABASE_URL=sqlite:///./app.db
```

Embeddings default to `auto` and use `sentence-transformers` when installed. To force a real semantic encoder:

```bash
pip install -r requirements-ml.txt
EMBEDDING_PROVIDER=sentence-transformers
EMBEDDING_MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
```

AI classification defaults to `auto`. It will only use a transformer-backed classifier when the configured model looks like a fine-tuned detector model. Raw backbone names such as `distilroberta-base` are intentionally rejected.

```bash
AI_CLASSIFIER_PROVIDER=transformers
AI_CLASSIFIER_MODEL_NAME=tdmills/roberta-ai-text-detector
```

If models are already cached locally and your environment blocks repeated Hugging Face network checks, keep:

```bash
HUGGINGFACE_LOCAL_FILES_ONLY=true
```

If you switch embedding providers or models after old scans already exist, rebuild stored document embeddings from the project root:

```bash
python scripts/rebuild_embeddings.py
```

This clears old sentence vectors and recreates them with the currently configured embedding provider so the Similar Documents panel stays consistent.

Queueing defaults to local mode. To enable Redis-backed jobs:

```bash
QUEUE_PROVIDER=redis
REDIS_URL=redis://localhost:6379/0
```

Vector search defaults to a local in-process provider:

```bash
VECTOR_INDEX_PROVIDER=local
```

Billing and feature access:

- scans consume credits based on word count
- classroom features are gated to the Educator plan
- billing summary is available in the dashboard
- Stripe-style webhook handling is scaffolded but not yet using official Stripe signature verification

Admin access:

- default admin email is controlled by `ADMIN_EMAIL`
- admin UI is available at `/admin`

## Migrations

Create and apply schema changes from the `backend/` directory:

```bash
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```

## Next Steps

1. Move from SQLite to PostgreSQL.
2. Add Redis plus background jobs for long-running scans.
3. Replace heuristic AI signals with a trained transformer ensemble.
4. Add `sentence-transformers` plus pgvector or FAISS for larger semantic search corpora.
5. Add PDF report generation.
6. Add Stripe webhooks and subscription enforcement.
7. Move inline job processing to a real worker queue.
8. Add classroom batch-upload UX and teacher-facing similarity reports.
9. Add CSV/file import for classroom submissions and background-only assignment analysis.
10. Add PDF teacher reports and detailed flagged-pair drilldowns.
