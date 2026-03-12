from __future__ import annotations

import json

from app.services.stripe_webhook_service import StripeWebhookService


def test_verify_and_parse_maps_subscription_update_event() -> None:
    service = StripeWebhookService()
    payload = {
        "type": "customer.subscription.updated",
        "data": {
            "object": {
                "id": "sub_123",
                "status": "active",
                "current_period_start": 1735689600,
                "current_period_end": 1738368000,
                "metadata": {"plan_id": "educator"},
            }
        },
    }

    event = service.verify_and_parse(json.dumps(payload).encode("utf-8"), None)

    assert event.subscription_id == "sub_123"
    assert event.status == "active"
    assert event.plan_id == "educator"
    assert event.current_period_start == "1735689600"
    assert event.current_period_end == "1738368000"


def test_verify_and_parse_maps_invoice_payment_failed() -> None:
    service = StripeWebhookService()
    payload = {
        "type": "invoice.payment_failed",
        "data": {"object": {"subscription": "sub_456", "status": "open"}},
    }

    event = service.verify_and_parse(json.dumps(payload).encode("utf-8"), None)

    assert event.subscription_id == "sub_456"
    assert event.status == "past_due"
