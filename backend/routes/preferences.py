"""User preferences routes (/preferences)."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.models.models import User, UserPreference
from backend.schemas.schemas import PreferenceOut, PreferenceUpdate
from backend.services.auth_service import get_optional_user
from backend.services.ml_service import ml_service

router = APIRouter(prefix="/preferences", tags=["Preferences"])


def _resolve_user(db: Session, current_user: Optional[User], user_id: Optional[int]) -> User:
    if current_user:
        return current_user
    if user_id:
        u = db.query(User).filter(User.user_id == user_id).first()
        if u:
            return u
    raise HTTPException(status_code=401, detail="Authentication or valid user_id required")


@router.get("", response_model=PreferenceOut)
def get_preferences(
    user_id: Optional[int] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> PreferenceOut:
    user = _resolve_user(db, current_user, user_id)
    pref = user.preferences
    if not pref:
        pref = UserPreference(
            user_id=user.user_id,
            budget_max=user.budget,
            dietary_preference=user.dietary_type,
            location_name=user.location,
            latitude=user.latitude,
            longitude=user.longitude,
        )
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return PreferenceOut.model_validate(pref)


@router.put("", response_model=PreferenceOut)
def update_preferences(
    payload: PreferenceUpdate,
    user_id: Optional[int] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> PreferenceOut:
    user = _resolve_user(db, current_user, user_id)
    pref = user.preferences
    if not pref:
        pref = UserPreference(user_id=user.user_id)
        db.add(pref)

    if payload.favourite_cuisine is not None:
        pref.favourite_cuisine = payload.favourite_cuisine
    if payload.budget_min is not None:
        pref.budget_min = payload.budget_min
    if payload.budget_max is not None:
        pref.budget_max = payload.budget_max
        user.budget = payload.budget_max
    if payload.dietary_preference is not None:
        pref.dietary_preference = payload.dietary_preference
        user.dietary_type = payload.dietary_preference
    if payload.favourite_dishes is not None:
        pref.favourite_dishes = payload.favourite_dishes
    if payload.location_name is not None:
        pref.location_name = payload.location_name
        user.location = payload.location_name
    if payload.latitude is not None:
        pref.latitude = payload.latitude
        user.latitude = payload.latitude
    if payload.longitude is not None:
        pref.longitude = payload.longitude
        user.longitude = payload.longitude

    db.commit()
    db.refresh(pref)
    ml_service.refresh(db)
    return PreferenceOut.model_validate(pref)
