from __future__ import annotations

from fastapi import HTTPException, status

from app.billing.plans import has_capability
from app.models.user import User


def require_capability(user: User, capability: str) -> None:
    if has_capability(user.plan, capability):
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail=f"Your current plan does not include '{capability}' access.",
    )
