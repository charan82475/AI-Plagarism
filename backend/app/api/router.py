from __future__ import annotations

from fastapi import APIRouter

from app.routes import admin, auth, billing, classrooms, reports, scans, similarity, users


api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(scans.router, prefix="/scans", tags=["scans"])
api_router.include_router(classrooms.router, prefix="/classrooms", tags=["classrooms"])
api_router.include_router(similarity.router, prefix="/similarity", tags=["similarity"])
api_router.include_router(billing.router, prefix="/billing", tags=["billing"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
