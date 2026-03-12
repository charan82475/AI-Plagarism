from __future__ import annotations

from app.billing.plans import get_plan, has_capability


def test_plan_catalog_contains_expected_plans() -> None:
    assert get_plan("free") is not None
    assert get_plan("student") is not None
    assert get_plan("pro") is not None
    assert get_plan("educator") is not None


def test_educator_has_classroom_capability() -> None:
    assert has_capability("educator", "classrooms") is True
    assert has_capability("free", "classrooms") is False
