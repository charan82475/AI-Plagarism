from __future__ import annotations

from typing import Dict, Union

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User


router = APIRouter()


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)) -> Dict[str, Union[str, int]]:
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "plan": current_user.plan,
        "credits": current_user.credits,
    }
