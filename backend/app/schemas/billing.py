from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class CheckoutSessionRequest(BaseModel):
    plan_id: str


class CheckoutSessionResponse(BaseModel):
    checkout_url: str
    plan_id: str
    subscription_id: str


class BillingSummaryResponse(BaseModel):
    plan_id: str
    plan_name: str
    credits_remaining: int
    monthly_credits: int
    price_inr: int
    features: List[str]


class WebhookSubscriptionEvent(BaseModel):
    subscription_id: str
    status: str
    plan_id: str
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
