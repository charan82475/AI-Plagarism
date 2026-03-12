from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass
from typing import Any, Dict, Optional, Union

from fastapi import HTTPException, status

from app.core.config import settings


@dataclass
class ParsedStripeEvent:
    event_type: str
    subscription_id: str
    status: str
    plan_id: str
    current_period_start: Optional[str]
    current_period_end: Optional[str]


class StripeWebhookService:
    def verify_and_parse(
        self,
        payload: bytes,
        signature: Optional[str],
    ) -> ParsedStripeEvent:
        if settings.stripe_webhook_verify:
            self._verify_signature(payload, signature)

        try:
            data = json.loads(payload.decode("utf-8"))
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Invalid webhook payload") from exc

        event_type = data.get("type", "")
        event_object = data.get("data", {}).get("object", {})
        subscription_id = (
            event_object.get("id")
            or event_object.get("subscription")
            or event_object.get("stripe_subscription_id")
            or ""
        )
        status_value = event_object.get("status", "")

        plan_id = (
            event_object.get("metadata", {}).get("plan_id")
            or self._extract_plan_id(event_object)
            or "free"
        )

        return ParsedStripeEvent(
            event_type=event_type,
            subscription_id=subscription_id,
            status=self._map_status(event_type, status_value),
            plan_id=plan_id,
            current_period_start=self._normalize_timestamp(event_object.get("current_period_start")),
            current_period_end=self._normalize_timestamp(event_object.get("current_period_end")),
        )

    def _verify_signature(self, payload: bytes, signature: Optional[str]) -> None:
        if not signature or not settings.stripe_webhook_secret:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing Stripe webhook signature configuration.",
            )

        try:
            import stripe

            stripe.Webhook.construct_event(
                payload=payload,
                sig_header=signature,
                secret=settings.stripe_webhook_secret,
            )
            return
        except Exception:
            pass

        expected = hmac.new(
            settings.stripe_webhook_secret.encode("utf-8"),
            payload,
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(expected, signature):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid Stripe webhook signature.",
            )

    def _extract_plan_id(self, event_object: Dict[str, Any]) -> Optional[str]:
        items = event_object.get("items", {}).get("data", [])
        if not items:
            return None
        price = items[0].get("price", {})
        return price.get("lookup_key") or price.get("nickname")

    def _map_status(self, event_type: str, current_status: str) -> str:
        if event_type == "customer.subscription.deleted":
            return "canceled"
        if event_type == "invoice.payment_failed":
            return "past_due"
        if event_type in {"invoice.paid", "customer.subscription.updated", "customer.subscription.created"}:
            return current_status or "active"
        return current_status or "active"

    def _normalize_timestamp(self, value: Union[int, str, None]) -> Optional[str]:
        if value is None:
            return None
        return str(value)
