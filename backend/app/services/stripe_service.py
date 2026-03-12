from __future__ import annotations

from dataclasses import dataclass

from fastapi import HTTPException

from app.core.config import settings


@dataclass
class StripeCheckoutResult:
    url: str
    customer_id: str
    subscription_id: str


class StripeService:
    def create_checkout_session(self, plan_id: str, user_email: str, user_id: str) -> StripeCheckoutResult:
        price_id = self._price_id_for_plan(plan_id)
        if settings.stripe_secret_key and price_id:
            try:
                import stripe

                stripe.api_key = settings.stripe_secret_key
                session = stripe.checkout.Session.create(
                    mode="subscription",
                    line_items=[{"price": price_id, "quantity": 1}],
                    customer_email=user_email,
                    success_url="http://localhost:3000/dashboard?checkout=success",
                    cancel_url="http://localhost:3000/pricing?checkout=cancelled",
                    metadata={"user_id": user_id, "plan_id": plan_id},
                )
                return StripeCheckoutResult(
                    url=session.url or "",
                    customer_id=session.customer or "",
                    subscription_id=session.subscription or "",
                )
            except Exception as exc:
                raise HTTPException(status_code=502, detail=f"Stripe checkout failed: {exc}") from exc

        return StripeCheckoutResult(
            url=f"https://checkout.stripe.com/pay/{plan_id}",
            customer_id=f"cus_{user_id[:8]}",
            subscription_id=f"sub_{plan_id}_{user_id[:8]}",
        )

    def _price_id_for_plan(self, plan_id: str) -> str:
        mapping = {
            "free": settings.stripe_price_free,
            "student": settings.stripe_price_student,
            "pro": settings.stripe_price_pro,
            "educator": settings.stripe_price_educator,
        }
        return mapping.get(plan_id, "")
