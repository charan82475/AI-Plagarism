from __future__ import annotations

from pydantic import BaseModel


class AdminUserSummary(BaseModel):
    id: str
    email: str
    full_name: str
    plan: str
    credits: int
    created_at: str


class AdminSubscriptionSummary(BaseModel):
    id: str
    user_id: str
    plan_id: str
    status: str
    stripe_customer_id: str
    stripe_subscription_id: str
    current_period_start: str
    current_period_end: str
    created_at: str


class AdminUsageSummary(BaseModel):
    id: str
    user_id: str
    document_id: str
    words_used: int
    entry_type: str
    created_at: str
