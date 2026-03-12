# Deployment Notes

## Recommended Initial Hosting

- Frontend: Vercel
- Backend: Render or Railway
- Database: Supabase Postgres
- Storage: Cloudflare R2 or AWS S3

## Required Environment Variables

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY`
- `APP_ENV`
- `SECRET_KEY`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `STRIPE_SECRET_KEY`
- `DATABASE_URL`

## Deployment Workflow

1. Install backend dependencies.
2. Run `alembic upgrade head` inside `backend/`.
3. Start Redis if using queued background jobs.
4. Start the API service.
5. Start `python worker.py` for RQ processing.
6. Deploy the frontend after setting `NEXT_PUBLIC_API_BASE_URL`.

## Docker Compose

For local full-stack boot:

```bash
docker compose up --build
```

This starts:

- Postgres
- Redis
- FastAPI backend
- worker process
- Next.js frontend

## Credentials To Set Before Real Deployment

- `SECRET_KEY`
- `DATABASE_URL`
- `REDIS_URL`
- `STRIPE_SECRET_KEY`
- `STRIPE_WEBHOOK_SECRET`
- `STRIPE_PRICE_STUDENT`
- `STRIPE_PRICE_PRO`
- `STRIPE_PRICE_EDUCATOR`
- `ADMIN_EMAIL`
