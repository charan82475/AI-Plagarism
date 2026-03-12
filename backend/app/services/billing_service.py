from __future__ import annotations

from datetime import datetime, timedelta

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.billing.plans import PlanDefinition, get_plan
from app.models.billing import Subscription
from app.models.user import User
from app.schemas.billing import (
    BillingSummaryResponse,
    CheckoutSessionRequest,
    CheckoutSessionResponse,
    WebhookSubscriptionEvent,
)
from app.services.stripe_service import StripeService


class BillingService:
    def __init__(self) -> None:
        self.stripe_service = StripeService()

    def create_checkout_session(
        self,
        db: Session,
        user: User,
        payload: CheckoutSessionRequest,
    ) -> CheckoutSessionResponse:
        plan = get_plan(payload.plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")

        now = datetime.utcnow()
        period_end = now + timedelta(days=30)
        checkout = self.stripe_service.create_checkout_session(plan.id, user.email, user.id)

        subscription = Subscription(
            user_id=user.id,
            plan_id=payload.plan_id,
            status="active",
            stripe_customer_id=checkout.customer_id,
            stripe_subscription_id=checkout.subscription_id,
            current_period_start=now,
            current_period_end=period_end,
        )
        db.add(subscription)
        user.plan = plan.id
        user.credits = plan.monthly_credits
        db.commit()
        db.refresh(subscription)

        return CheckoutSessionResponse(
            checkout_url=checkout.url,
            plan_id=payload.plan_id,
            subscription_id=subscription.id,
        )

    def get_billing_summary(self, user: User) -> BillingSummaryResponse:
        plan = get_plan(user.plan) or get_plan("free")
        assert plan is not None
        return BillingSummaryResponse(
            plan_id=plan.id,
            plan_name=plan.name,
            credits_remaining=user.credits,
            monthly_credits=plan.monthly_credits,
            price_inr=plan.monthly_price_inr,
            features=plan.features,
        )

    def handle_subscription_webhook(
        self,
        db: Session,
        payload: WebhookSubscriptionEvent,
    ) -> None:
        subscription = (
            db.query(Subscription)
            .filter(Subscription.stripe_subscription_id == payload.subscription_id)
            .first()
        )
        if not subscription:
            raise HTTPException(status_code=404, detail="Subscription not found")

        plan = get_plan(payload.plan_id)
        if not plan:
            raise HTTPException(status_code=404, detail="Plan not found")

        user = db.query(User).filter(User.id == subscription.user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        previous_plan = user.plan
        previous_period_end = subscription.current_period_end

        subscription.status = payload.status
        subscription.plan_id = payload.plan_id
        if payload.current_period_start:
            subscription.current_period_start = payload.current_period_start
        if payload.current_period_end:
            subscription.current_period_end = payload.current_period_end

        if payload.status == "active":
            self._apply_active_subscription(
                user,
                subscription,
                plan,
                previous_plan,
                previous_period_end,
            )
        elif payload.status in {"canceled", "past_due", "unpaid"}:
            self._apply_inactive_subscription(user)

        db.commit()

    def _apply_active_subscription(
        self,
        user: User,
        subscription: Subscription,
        plan: PlanDefinition,
        previous_plan: str,
        previous_period_end: datetime,
    ) -> None:
        user.plan = plan.id

        if previous_plan != plan.id:
            user.credits = plan.monthly_credits
            return

        now = datetime.utcnow()
        if subscription.current_period_end and subscription.current_period_end <= now:
            user.credits = plan.monthly_credits
            return

        if previous_period_end and subscription.current_period_end > previous_period_end:
            user.credits = plan.monthly_credits

    def _apply_inactive_subscription(self, user: User) -> None:
        free_plan = get_plan("free")
        assert free_plan is not None
        user.plan = free_plan.id
        user.credits = min(user.credits, free_plan.monthly_credits)
