from __future__ import annotations

from typing import List

from sqlalchemy.orm import Session

from app.models.billing import Subscription, UsageLedger
from app.models.user import User
from app.schemas.admin import (
    AdminSubscriptionSummary,
    AdminUsageSummary,
    AdminUserSummary,
)


class AdminService:
    def list_users(self, db: Session) -> List[AdminUserSummary]:
        users = db.query(User).order_by(User.created_at.desc()).limit(100).all()
        return [
            AdminUserSummary(
                id=user.id,
                email=user.email,
                full_name=user.full_name,
                plan=user.plan,
                credits=user.credits,
                created_at=user.created_at.isoformat(),
            )
            for user in users
        ]

    def list_subscriptions(self, db: Session) -> List[AdminSubscriptionSummary]:
        subscriptions = (
            db.query(Subscription)
            .order_by(Subscription.created_at.desc())
            .limit(100)
            .all()
        )
        return [
            AdminSubscriptionSummary(
                id=item.id,
                user_id=item.user_id,
                plan_id=item.plan_id,
                status=item.status,
                stripe_customer_id=item.stripe_customer_id,
                stripe_subscription_id=item.stripe_subscription_id,
                current_period_start=item.current_period_start.isoformat(),
                current_period_end=item.current_period_end.isoformat(),
                created_at=item.created_at.isoformat(),
            )
            for item in subscriptions
        ]

    def list_usage(self, db: Session) -> List[AdminUsageSummary]:
        entries = db.query(UsageLedger).order_by(UsageLedger.created_at.desc()).limit(200).all()
        return [
            AdminUsageSummary(
                id=item.id,
                user_id=item.user_id,
                document_id=item.document_id,
                words_used=item.words_used,
                entry_type=item.entry_type,
                created_at=item.created_at.isoformat(),
            )
            for item in entries
        ]
