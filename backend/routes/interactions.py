"""User interaction tracking routes (views, clicks, recently viewed)."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.models.models import FoodItem, Restaurant, User, UserInteraction
from backend.schemas.schemas import InteractionCreate
from backend.services.auth_service import get_optional_user

router = APIRouter(prefix="/interactions", tags=["Interactions"])


@router.post("")
def log_interaction(
    payload: InteractionCreate,
    user_id: Optional[int] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> dict:
    uid = current_user.user_id if current_user else user_id
    if not uid:
        raise HTTPException(status_code=401, detail="Authentication or user_id required")

    inter = UserInteraction(
        user_id=uid,
        food_id=payload.food_id,
        interaction_type=payload.interaction_type,
        created_at=datetime.now(timezone.utc),
    )
    db.add(inter)
    db.commit()
    return {"status": "logged", "interaction_id": inter.interaction_id}


@router.get("/recent/{user_id}")
def recently_viewed(user_id: int, limit: int = Query(default=6, ge=1, le=20), db: Session = Depends(get_db)) -> dict:
    rows = (
        db.query(UserInteraction, FoodItem, Restaurant)
        .join(FoodItem, UserInteraction.food_id == FoodItem.food_id)
        .join(Restaurant, FoodItem.restaurant_id == Restaurant.restaurant_id)
        .filter(UserInteraction.user_id == user_id)
        .order_by(UserInteraction.created_at.desc())
        .limit(50)
        .all()
    )
    seen = set()
    items = []
    for inter, f, r in rows:
        if f.food_id in seen:
            continue
        seen.add(f.food_id)
        items.append(
            {
                "food_id": f.food_id,
                "food_name": f.food_name,
                "restaurant_id": r.restaurant_id,
                "restaurant": r.name,
                "cuisine": f.cuisine,
                "price": f.price,
                "dietary_type": f.dietary_type,
                "image_url": f.image_url,
                "average_rating": f.average_rating,
                "viewed_at": inter.created_at.isoformat() if inter.created_at else "",
            }
        )
        if len(items) >= limit:
            break
    return {"user_id": user_id, "items": items}
