from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.utils.security import hash_password


class UserService:
    def get_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.scalar(select(User).where(User.email == email))

    def get_or_create_demo_user(self, db: Session) -> User:
        email = "demo@veritext.local"
        user = self.get_by_email(db, email)
        if user:
            return user

        user = User(
            email=email,
            password_hash=hash_password("demo-password"),
            full_name="Demo User",
            plan="free",
            credits=5000,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
