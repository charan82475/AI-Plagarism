# Billing

## Current Behavior

The app now enforces word-credit limits based on the user plan.

Plan catalog lives in `backend/app/billing/plans.py`.

Current plans:

- `free`
- `student`
- `pro`
- `educator`

## Capability Gating

Feature access is gated by plan capabilities.

Examples:

- classroom tools require `educator`
- similarity report export requires report/export capability
- scans require enough remaining credits

## Credit Enforcement

Scans consume credits based on word count.

Current rule:

- `1 word = 1 credit`

Enforcement happens in `backend/app/services/scan_service.py`.

If the user lacks credits, the scan request fails with a payment-required style error.

## Checkout Behavior

Checkout is still Stripe-shaped but mocked.

Current behavior in `backend/app/services/billing_service.py`:

- creates a subscription record
- updates the user plan
- resets credits to the selected plan allowance

## API Surface

- `POST /api/v1/billing/checkout`
- `GET /api/v1/billing/summary`
- `POST /api/v1/billing/webhooks/stripe`

## Webhook Processing

The Stripe webhook endpoint now expects a raw event payload.

Current behavior:

- optional signature verification controlled by env vars
- parses Stripe-style event envelopes
- maps subscription events into internal subscription updates

Current mapped event types:

- `customer.subscription.created`
- `customer.subscription.updated`
- `customer.subscription.deleted`
- `invoice.paid`
- `invoice.payment_failed`

Environment:

- `STRIPE_WEBHOOK_SECRET`
- `STRIPE_WEBHOOK_VERIFY`

## Next Upgrades

1. replace mock HMAC verification with official Stripe signature verification
2. separate monthly renewal from immediate checkout plan changes
3. add usage ledger views for admins and users
4. expose admin tooling for subscription inspection and replay
