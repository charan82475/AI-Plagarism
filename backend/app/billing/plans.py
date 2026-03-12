from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class PlanDefinition:
    id: str
    name: str
    monthly_price_inr: int
    monthly_credits: int
    features: List[str]
    capabilities: List[str]


PLAN_CATALOG: Dict[str, PlanDefinition] = {
    "free": PlanDefinition(
        id="free",
        name="Free",
        monthly_price_inr=0,
        monthly_credits=1000,
        features=["1,000 words/day", "Basic scan history"],
        capabilities=["scan_basic"],
    ),
    "student": PlanDefinition(
        id="student",
        name="Student",
        monthly_price_inr=299,
        monthly_credits=20000,
        features=["20,000 words/month", "AI and plagiarism scans"],
        capabilities=["scan_basic", "reports_basic"],
    ),
    "pro": PlanDefinition(
        id="pro",
        name="Pro",
        monthly_price_inr=799,
        monthly_credits=100000,
        features=["100,000 words/month", "Reports and source matches"],
        capabilities=["scan_basic", "reports_basic", "reports_export"],
    ),
    "educator": PlanDefinition(
        id="educator",
        name="Educator",
        monthly_price_inr=2499,
        monthly_credits=300000,
        features=["300,000 words/month", "Classrooms and similarity analysis"],
        capabilities=[
            "scan_basic",
            "reports_basic",
            "reports_export",
            "classrooms",
            "assignment_similarity",
            "csv_import",
        ],
    ),
}


def get_plan(plan_id: str) -> Optional[PlanDefinition]:
    return PLAN_CATALOG.get(plan_id)


def has_capability(plan_id: str, capability: str) -> bool:
    plan = get_plan(plan_id)
    if not plan:
        return False
    return capability in plan.capabilities
