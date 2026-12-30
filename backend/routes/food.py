"""Food discovery, trending, and smart price comparison routes."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.models.models import FoodItem, Rating, Restaurant, User
from backend.services.ml_service import ml_service
from machine_learning.preprocessing import is_dietary_allowed

router = APIRouter(prefix="/food", tags=["Food"])


@router.get("")
def list_food_items(
    cuisine: Optional[str] = Query(default=None),
    dietary: Optional[str] = Query(default=None),
    max_price: Optional[int] = Query(default=None),
    mood: Optional[str] = Query(default=None),
    city: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=60, ge=1, le=250),
    db: Session = Depends(get_db),
) -> dict:
    rows = (
        db.query(FoodItem, Restaurant)
        .join(Restaurant, FoodItem.restaurant_id == Restaurant.restaurant_id)
        .all()
    )
    items = []
    for f, r in rows:
        if cuisine and cuisine.lower() != "all" and cuisine.lower() not in f.cuisine.lower():
            continue
        if dietary and dietary.lower() != "all" and not is_dietary_allowed(
            dietary, f.dietary_type, exact=(dietary == "Non-Veg")
        ):
            continue
        if max_price is not None and f.price > max_price:
            continue
        if mood and mood.lower() != "all" and mood.lower() not in (f.mood_tags or "").lower():
            continue
        if city and city.lower() != "all" and city.lower() not in r.city.lower():
            continue
        if search:
            s = search.lower()
            if s not in f.food_name.lower() and s not in f.ingredients.lower() and s not in r.name.lower():
                continue
        items.append(
            {
                "food_id": f.food_id,
                "food_name": f.food_name,
                "restaurant_id": r.restaurant_id,
                "restaurant": r.name,
                "restaurant_location": r.location,
                "city": r.city,
                "category": f.category,
                "cuisine": f.cuisine,
                "price": f.price,
                "dietary_type": f.dietary_type,
                "ingredients": f.ingredients,
                "mood_tags": f.mood_tags,
                "image_url": f.image_url,
                "average_rating": f.average_rating,
            }
        )

    items.sort(key=lambda x: x["average_rating"], reverse=True)
    return {"count": len(items), "items": items[:limit]}


@router.get("/trending")
def trending_food(
    city: Optional[str] = Query(default=None),
    dietary: Optional[str] = Query(default=None),
    latitude: Optional[float] = Query(default=None),
    longitude: Optional[float] = Query(default=None),
    limit: int = Query(default=8, ge=1, le=30),
    db: Session = Depends(get_db),
) -> dict:
    items = ml_service.get_trending_foods(
        db=db, city=city, dietary=dietary, lat=latitude, lng=longitude, limit=limit
    )
    return {"count": len(items), "items": items}


@router.get("/{food_id}/price-comparison")
def price_comparison(food_id: int, db: Session = Depends(get_db)) -> dict:
    target = db.query(FoodItem).filter(FoodItem.food_id == food_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Food item not found")

    matches = (
        db.query(FoodItem, Restaurant)
        .join(Restaurant, FoodItem.restaurant_id == Restaurant.restaurant_id)
        .filter(FoodItem.food_name == target.food_name)
        .order_by(FoodItem.price.asc())
        .all()
    )

    if len(matches) <= 1:
        matches = (
            db.query(FoodItem, Restaurant)
            .join(Restaurant, FoodItem.restaurant_id == Restaurant.restaurant_id)
            .filter(FoodItem.cuisine == target.cuisine, FoodItem.category == target.category)
            .order_by(FoodItem.price.asc())
            .limit(6)
            .all()
        )

    options = [
        {
            "food_id": f.food_id,
            "food_name": f.food_name,
            "restaurant_id": r.restaurant_id,
            "restaurant": r.name,
            "location": r.location,
            "city": r.city,
            "price": f.price,
            "average_rating": f.average_rating,
            "is_current": f.food_id == food_id,
        }
        for f, r in matches
    ]
    return {"food_name": target.food_name, "options": options}


@router.get("/{food_id}")
def get_food_detail(food_id: int, db: Session = Depends(get_db)) -> dict:
    row = (
        db.query(FoodItem, Restaurant)
        .join(Restaurant, FoodItem.restaurant_id == Restaurant.restaurant_id)
        .filter(FoodItem.food_id == food_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Food item not found")
    food, rest = row

    reviews_rows = (
        db.query(Rating, User)
        .join(User, Rating.user_id == User.user_id)
        .filter(Rating.food_id == food_id)
        .order_by(Rating.created_at.desc())
        .limit(20)
        .all()
    )

    return {
        "food_id": food.food_id,
        "food_name": food.food_name,
        "category": food.category,
        "cuisine": food.cuisine,
        "price": food.price,
        "dietary_type": food.dietary_type,
        "ingredients": food.ingredients,
        "mood_tags": food.mood_tags,
        "image_url": food.image_url,
        "average_rating": food.average_rating,
        "restaurant": {
            "restaurant_id": rest.restaurant_id,
            "name": rest.name,
            "location": rest.location,
            "city": rest.city,
            "latitude": rest.latitude,
            "longitude": rest.longitude,
            "average_rating": rest.average_rating,
            "price_range": rest.price_range,
        },
        "reviews": [
            {
                "rating_id": rt.rating_id,
                "user_id": u.user_id,
                "user_name": u.name,
                "rating": rt.rating,
                "review": rt.review,
                "created_at": rt.created_at.isoformat() if rt.created_at else "",
            }
            for rt, u in reviews_rows
        ],
        "similar_foods": ml_service.get_similar_foods(db, food_id, top_k=4),
    }
