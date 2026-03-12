from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User
from app.schemas.auth import AuthResponse, LoginRequest, SignupRequest
from app.utils.security import hash_password, issue_access_token, verify_password


class AuthService:
    def signup(self, db: Session, payload: SignupRequest) -> AuthResponse:
        existing_user = db.query(User).filter(User.email == payload.email).first()
        if existing_user:
            raise HTTPException(status_code=409, detail="Email already registered")

        user = User(
            email=payload.email,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name,
            plan="free",
            credits=1000,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        return AuthResponse(
            access_token=issue_access_token(user.id, user.email),
            user_id=user.id,
            email=user.email,
        )

    def login(self, db: Session, payload: LoginRequest) -> AuthResponse:
        user = db.query(User).filter(User.email == payload.email).first()
        if not user or not verify_password(payload.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        return AuthResponse(
            access_token=issue_access_token(user.id, user.email),
            user_id=user.id,
            email=user.email,
        )
