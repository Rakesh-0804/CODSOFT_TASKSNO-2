"""Authentication routes (/auth/register, /auth/login, /auth/me)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.models.models import User, UserPreference
from backend.schemas.schemas import AuthResponse, UserLogin, UserOut, UserRegister
from backend.services.auth_service import (
    create_access_token,
    get_current_user,
    hash_password,
    verify_password,
)
from backend.services.ml_service import ml_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister, db: Session = Depends(get_db)) -> AuthResponse:
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email is already registered")

    user = User(
        name=payload.name.strip(),
        email=payload.email.lower().strip(),
        password_hash=hash_password(payload.password),
        budget=payload.budget,
        dietary_type=payload.dietary_type,
        location=payload.location,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.add(user)
    db.flush()

    pref = UserPreference(
        user_id=user.user_id,
        favourite_cuisine=payload.favourite_cuisine,
        budget_min=40,
        budget_max=payload.budget,
        dietary_preference=payload.dietary_type,
        favourite_dishes="",
        location_name=payload.location,
        latitude=payload.latitude,
        longitude=payload.longitude,
    )
    db.add(pref)
    db.commit()
    db.refresh(user)
    ml_service.refresh(db)

    token = create_access_token(user.user_id, user.email)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/login", response_model=AuthResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)) -> AuthResponse:
    user = db.query(User).filter(User.email == payload.email.lower().strip()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    token = create_access_token(user.user_id, user.email)
    return AuthResponse(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> UserOut:
    return UserOut.model_validate(current_user)
