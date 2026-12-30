"""Restaurant discovery routes (/restaurants, /restaurants/nearby)."""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.models.models import Restaurant
from backend.services.location_service import discover_surroundings_from_osm
from backend.services.ml_service import ml_service
from machine_learning.preprocessing import haversine_km, is_dietary_allowed

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])


def _serialize_restaurant(
    r: Restaurant,
    distance_km: Optional[float] = None,
    include_menu: bool = False,
) -> dict:
    data = {
        "restaurant_id": r.restaurant_id,
        "name": r.name,
        "location": r.location,
        "city": r.city,
        "latitude": r.latitude,
        "longitude": r.longitude,
        "cuisine": r.cuisine,
        "average_rating": r.average_rating,
        "price_range": r.price_range,
        "description": r.description,
        "distance_km": distance_km,
        "dish_count": len(r.food_items),
    }
    if include_menu:
        data["menu"] = [
            {
                "food_id": f.food_id,
                "food_name": f.food_name,
                "category": f.category,
                "cuisine": f.cuisine,
                "price": f.price,
                "dietary_type": f.dietary_type,
                "ingredients": f.ingredients,
                "mood_tags": f.mood_tags,
                "image_url": f.image_url,
                "average_rating": f.average_rating,
            }
            for f in r.food_items
        ]
    return data


@router.get("")
def list_restaurants(
    city: Optional[str] = Query(default=None),
    cuisine: Optional[str] = Query(default=None),
    max_price: Optional[int] = Query(default=None),
    dietary: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> dict:
    query = db.query(Restaurant)
    if city and city.lower() != "all":
        query = query.filter(Restaurant.city.ilike(f"%{city}%"))
    if cuisine and cuisine.lower() != "all":
        query = query.filter(Restaurant.cuisine.ilike(f"%{cuisine}%"))
    if max_price is not None:
        query = query.filter(Restaurant.price_range <= max_price)
    if search:
        query = query.filter(
            (Restaurant.name.ilike(f"%{search}%")) | (Restaurant.location.ilike(f"%{search}%"))
        )

    restaurants = query.order_by(Restaurant.average_rating.desc()).all()
    if dietary and dietary.lower() != "all":
        restaurants = [
            r
            for r in restaurants
            if any(is_dietary_allowed(dietary, f.dietary_type, exact=(dietary == "Non-Veg")) for f in r.food_items)
        ]

    return {
        "count": len(restaurants),
        "restaurants": [_serialize_restaurant(r, include_menu=True) for r in restaurants],
    }


@router.get("/nearby")
def nearby_restaurants(
    latitude: float = Query(default=15.8281),
    longitude: float = Query(default=78.0373),
    radius_km: float = Query(default=15.0, ge=0.5, le=1000.0),
    max_price: Optional[int] = Query(default=None),
    cuisine: Optional[str] = Query(default=None),
    dietary: Optional[str] = Query(default=None),
    discover_surroundings: bool = Query(default=True),
    db: Session = Depends(get_db),
) -> dict:
    surroundings_note = ""
    if discover_surroundings:
        added, surroundings_note = discover_surroundings_from_osm(db, latitude, longitude, radius_km=radius_km)
        if added > 0:
            ml_service.refresh(db)

    restaurants = db.query(Restaurant).all()
    results = []
    for r in restaurants:
        dist = haversine_km(latitude, longitude, r.latitude, r.longitude)
        if dist > radius_km:
            continue
        if max_price is not None and r.price_range > max_price:
            continue
        if cuisine and cuisine.lower() != "all" and cuisine.lower() not in r.cuisine.lower():
            continue
        if dietary and dietary.lower() != "all":
            exact = dietary == "Non-Veg"
            if not any(is_dietary_allowed(dietary, f.dietary_type, exact=exact) for f in r.food_items):
                continue
        results.append(_serialize_restaurant(r, distance_km=dist, include_menu=True))

    results.sort(key=lambda x: x["distance_km"])

    fallback_used = False
    if not results and restaurants:
        fallback_used = True
        for r in restaurants:
            dist = haversine_km(latitude, longitude, r.latitude, r.longitude)
            if cuisine and cuisine.lower() != "all" and cuisine.lower() not in r.cuisine.lower():
                continue
            results.append(_serialize_restaurant(r, distance_km=dist, include_menu=True))
        results.sort(key=lambda x: x["distance_km"])
        results = results[:12]
        surroundings_note = (
            f"No outlets within {radius_km} km of ({latitude:.3f}, {longitude:.3f}); "
            "showing nearest available FoodWise outlets sorted by distance."
        )

    return {
        "user_location": {"latitude": latitude, "longitude": longitude},
        "radius_km": radius_km,
        "count": len(results),
        "fallback_used": fallback_used,
        "surroundings_note": surroundings_note,
        "restaurants": results,
    }


@router.get("/{restaurant_id}")
def get_restaurant(restaurant_id: int, db: Session = Depends(get_db)) -> dict:
    r = db.query(Restaurant).filter(Restaurant.restaurant_id == restaurant_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return _serialize_restaurant(r, include_menu=True)
