from __future__ import annotations

import pytest
from fastapi import HTTPException

from app.models.user import User
from app.services.scan_service import ScanService


def test_scan_allowance_rejects_when_credits_are_insufficient() -> None:
    service = ScanService()
    user = User(
        email="test@example.com",
        password_hash="x",
        full_name="Test User",
        plan="free",
        credits=10,
    )

    with pytest.raises(HTTPException) as exc:
        service._enforce_scan_allowance(user, 50)

    assert exc.value.status_code == 402


def test_scan_allowance_accepts_when_credits_are_sufficient() -> None:
    service = ScanService()
    user = User(
        email="test@example.com",
        password_hash="x",
        full_name="Test User",
        plan="student",
        credits=500,
    )

    service._enforce_scan_allowance(user, 200)
