"""Favorites routes (/favorites)."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.models.models import Favorite, FoodItem, Restaurant, User, UserInteraction
from backend.schemas.schemas import FavoriteCreate
from backend.services.auth_service import get_optional_user

router = APIRouter(prefix="/favorites", tags=["Favorites"])


def _resolve_user_id(current_user: Optional[User], user_id: Optional[int]) -> int:
    uid = current_user.user_id if current_user else user_id
    if not uid:
        raise HTTPException(status_code=401, detail="Authentication or user_id is required")
    return uid


@router.get("")
def get_favorites(
    user_id: Optional[int] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> dict:
    uid = _resolve_user_id(current_user, user_id)
    favs = db.query(Favorite).filter(Favorite.user_id == uid).order_by(Favorite.created_at.desc()).all()

    items = []
    for fav in favs:
        food = db.query(FoodItem).filter(FoodItem.food_id == fav.food_id).first() if fav.food_id else None
        rest_id = fav.restaurant_id or (food.restaurant_id if food else None)
        rest = db.query(Restaurant).filter(Restaurant.restaurant_id == rest_id).first() if rest_id else None
        items.append(
            {
                "favorite_id": fav.favorite_id,
                "user_id": fav.user_id,
                "food_id": fav.food_id,
                "restaurant_id": rest_id,
                "food_name": food.food_name if food else None,
                "cuisine": food.cuisine if food else (rest.cuisine if rest else None),
                "price": food.price if food else None,
                "dietary_type": food.dietary_type if food else None,
                "average_rating": food.average_rating if food else (rest.average_rating if rest else None),
                "restaurant_name": rest.name if rest else None,
                "restaurant_location": rest.location if rest else None,
                "created_at": fav.created_at.isoformat() if fav.created_at else "",
            }
        )
    return {"user_id": uid, "count": len(items), "favorites": items}


@router.post("")
def add_favorite(
    payload: FavoriteCreate,
    user_id: Optional[int] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> dict:
    uid = _resolve_user_id(current_user, user_id)
    if not payload.food_id and not payload.restaurant_id:
        raise HTTPException(status_code=400, detail="Provide food_id or restaurant_id")

    rest_id = payload.restaurant_id
    if payload.food_id and not rest_id:
        food = db.query(FoodItem).filter(FoodItem.food_id == payload.food_id).first()
        if not food:
            raise HTTPException(status_code=404, detail="Food item not found")
        rest_id = food.restaurant_id

    existing = (
        db.query(Favorite)
        .filter(
            Favorite.user_id == uid,
            Favorite.food_id == payload.food_id,
            Favorite.restaurant_id == rest_id,
        )
        .first()
    )
    if existing:
        return {"message": "Already in favorites", "favorite_id": existing.favorite_id}

    fav = Favorite(user_id=uid, restaurant_id=rest_id, food_id=payload.food_id)
    db.add(fav)
    if payload.food_id:
        db.add(UserInteraction(user_id=uid, food_id=payload.food_id, interaction_type="favorite"))
    db.commit()
    db.refresh(fav)
    return {"message": "Saved to favorites", "favorite_id": fav.favorite_id}


@router.delete("/{favorite_id}")
def delete_favorite(
    favorite_id: int,
    user_id: Optional[int] = Query(default=None),
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> dict:
    uid = _resolve_user_id(current_user, user_id)
    fav = db.query(Favorite).filter(Favorite.favorite_id == favorite_id, Favorite.user_id == uid).first()
    if not fav:
        raise HTTPException(status_code=404, detail="Favorite not found")
    db.delete(fav)
    db.commit()
    return {"message": "Removed from favorites"}
