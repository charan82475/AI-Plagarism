from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.config import settings
from app.database.session import get_db
from app.models.user import User
from app.schemas.admin import (
    AdminSubscriptionSummary,
    AdminUsageSummary,
    AdminUserSummary,
)
from app.services.admin_service import AdminService


router = APIRouter()
admin_service = AdminService()


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.email != settings.admin_email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


@router.get("/users", response_model=List[AdminUserSummary])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> List[AdminUserSummary]:
    return admin_service.list_users(db)


@router.get("/subscriptions", response_model=List[AdminSubscriptionSummary])
def list_subscriptions(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> List[AdminSubscriptionSummary]:
    return admin_service.list_subscriptions(db)


@router.get("/usage", response_model=List[AdminUsageSummary])
def list_usage(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> List[AdminUsageSummary]:
    return admin_service.list_usage(db)
