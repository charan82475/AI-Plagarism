from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, Optional

from fastapi import APIRouter, Depends, Header, Request
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.billing import (
    BillingSummaryResponse,
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    WebhookSubscriptionEvent,
)
from app.services.billing_service import BillingService
from app.services.stripe_webhook_service import StripeWebhookService


router = APIRouter()
billing_service = BillingService()
stripe_webhook_service = StripeWebhookService()


@router.post("/checkout", response_model=CheckoutSessionResponse)
def create_checkout_session(
    payload: CheckoutSessionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CheckoutSessionResponse:
    return billing_service.create_checkout_session(db, current_user, payload)


@router.get("/summary", response_model=BillingSummaryResponse)
def get_billing_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> BillingSummaryResponse:
    return billing_service.get_billing_summary(current_user)


@router.post("/webhooks/stripe")
async def handle_stripe_webhook(
    request: Request,
    db: Session = Depends(get_db),
    stripe_signature: Optional[str] = Header(default=None, alias="Stripe-Signature"),
) -> Dict[str, str]:
    raw_body = await request.body()
    event = stripe_webhook_service.verify_and_parse(raw_body, stripe_signature)
    payload = WebhookSubscriptionEvent(
        subscription_id=event.subscription_id,
        status=event.status,
        plan_id=event.plan_id,
        current_period_start=_parse_event_datetime(event.current_period_start),
        current_period_end=_parse_event_datetime(event.current_period_end),
    )
    billing_service.handle_subscription_webhook(db, payload)
    return {"status": "ok"}


def _parse_event_datetime(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    if value.isdigit():
        return datetime.fromtimestamp(int(value), tz=timezone.utc).replace(tzinfo=None)
    return datetime.fromisoformat(value.replace("Z", "+00:00")).replace(tzinfo=None)
