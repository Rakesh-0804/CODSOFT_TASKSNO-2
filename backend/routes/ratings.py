"""Rating & feedback routes with live ML preference & model updates."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.models.models import FoodItem, Rating, Restaurant, User
from backend.schemas.schemas import RatingCreate
from backend.services.auth_service import get_optional_user
from backend.services.ml_service import ml_service

router = APIRouter(prefix="/ratings", tags=["Ratings"])


@router.post("")
def submit_rating(
    payload: RatingCreate,
    user_id: Optional[int] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> dict:
    eff_user_id = current_user.user_id if current_user else user_id
    if not eff_user_id:
        raise HTTPException(status_code=401, detail="Authentication or user_id is required")

    food = db.query(FoodItem).filter(FoodItem.food_id == payload.food_id).first()
    if not food:
        raise HTTPException(status_code=404, detail="Food item not found")

    existing = (
        db.query(Rating)
        .filter(Rating.user_id == eff_user_id, Rating.food_id == payload.food_id)
        .first()
    )
    if existing:
        existing.rating = payload.rating
        existing.review = payload.review
        existing.created_at = datetime.now(timezone.utc)
        rating_obj = existing
    else:
        rating_obj = Rating(
            user_id=eff_user_id,
            food_id=payload.food_id,
            rating=payload.rating,
            review=payload.review,
            created_at=datetime.now(timezone.utc),
        )
        db.add(rating_obj)

    db.flush()

    food_ratings = db.query(Rating).filter(Rating.food_id == payload.food_id).all()
    if food_ratings:
        food.average_rating = round(sum(r.rating for r in food_ratings) / len(food_ratings), 2)

    rest = db.query(Restaurant).filter(Restaurant.restaurant_id == food.restaurant_id).first()
    if rest:
        rest_ratings = (
            db.query(Rating)
            .join(FoodItem, Rating.food_id == FoodItem.food_id)
            .filter(FoodItem.restaurant_id == rest.restaurant_id)
            .all()
        )
        if rest_ratings:
            rest.average_rating = round(sum(r.rating for r in rest_ratings) / len(rest_ratings), 2)

    if payload.rating >= 5:
        user_obj = db.query(User).filter(User.user_id == eff_user_id).first()
        if user_obj and user_obj.preferences:
            favs = [c.strip() for c in (user_obj.preferences.favourite_cuisine or "").split(",") if c.strip()]
            if food.cuisine not in favs:
                favs.append(food.cuisine)
                user_obj.preferences.favourite_cuisine = ", ".join(favs[:5])

    db.commit()
    db.refresh(rating_obj)
    ml_service.refresh(db)

    return {
        "message": "Rating saved and ML recommendations updated",
        "rating": {
            "rating_id": rating_obj.rating_id,
            "user_id": rating_obj.user_id,
            "food_id": rating_obj.food_id,
            "rating": rating_obj.rating,
            "review": rating_obj.review,
            "food_average_rating": food.average_rating,
        },
    }


@router.get("/user/{user_id}")
def get_user_ratings(user_id: int, db: Session = Depends(get_db)) -> dict:
    rows = (
        db.query(Rating, FoodItem, Restaurant)
        .join(FoodItem, Rating.food_id == FoodItem.food_id)
        .join(Restaurant, FoodItem.restaurant_id == Restaurant.restaurant_id)
        .filter(Rating.user_id == user_id)
        .order_by(Rating.created_at.desc())
        .all()
    )
    return {
        "user_id": user_id,
        "count": len(rows),
        "ratings": [
            {
                "rating_id": rt.rating_id,
                "user_id": rt.user_id,
                "food_id": f.food_id,
                "food_name": f.food_name,
                "cuisine": f.cuisine,
                "price": f.price,
                "dietary_type": f.dietary_type,
                "restaurant_id": r.restaurant_id,
                "restaurant_name": r.name,
                "rating": rt.rating,
                "review": rt.review,
                "created_at": rt.created_at.isoformat() if rt.created_at else "",
            }
            for rt, f, r in rows
        ],
    }
