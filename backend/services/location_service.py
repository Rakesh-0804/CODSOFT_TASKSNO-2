"""Location & OpenStreetMap Overpass surroundings discovery service."""

from __future__ import annotations

import logging
import random
from typing import Dict, Tuple

import httpx
from sqlalchemy.orm import Session

from backend.models.models import FoodItem, Restaurant
from machine_learning.dataset.generate_dataset import CUISINE_DISH_CATALOG, CUISINE_LIST, resolve_food_image
from machine_learning.preprocessing import haversine_km

logger = logging.getLogger(__name__)

_OVERPASS_QUERIED_BUCKETS: set[Tuple[float, float]] = set()


def _map_osm_cuisine(raw_cuisine: str, name: str) -> str:
    text = f"{raw_cuisine} {name}".lower()
    if any(k in text for k in ["pizza", "italian", "pasta"]):
        return "Italian"
    if any(k in text for k in ["chinese", "noodle", "wok", "asian", "momos"]):
        return "Chinese"
    if any(k in text for k in ["burger", "fast_food", "sandwich", "cafe", "shawarma"]):
        return "Fast Food"
    if any(k in text for k in ["salad", "healthy", "vegan", "organic"]):
        return "Healthy & Salads"
    if any(k in text for k in ["ice_cream", "bakery", "sweet", "dessert", "cake"]):
        return "Desserts & Sweets"
    if any(k in text for k in ["north", "tandoor", "biryani", "mughlai", "punjabi"]):
        return "North Indian"
    return "South Indian"


def discover_surroundings_from_osm(
    db: Session,
    latitude: float,
    longitude: float,
    radius_km: float = 10.0,
) -> Tuple[int, str]:
    """Query OpenStreetMap Overpass API for real surrounding restaurants when few seeded outlets exist."""
    existing = db.query(Restaurant).all()
    nearby_existing = [
        r for r in existing if haversine_km(latitude, longitude, r.latitude, r.longitude) <= radius_km
    ]
    if len(nearby_existing) >= 6:
        return 0, f"Found {len(nearby_existing)} outlets within {radius_km} km in FoodWise database."

    bucket = (round(latitude, 2), round(longitude, 2))
    if bucket in _OVERPASS_QUERIED_BUCKETS:
        return 0, f"Loaded {len(nearby_existing)} nearby outlets around your location."

    _OVERPASS_QUERIED_BUCKETS.add(bucket)
    radius_m = int(min(max(radius_km * 1000, 2000), 15000))
    overpass_query = (
        f"[out:json][timeout:4];"
        f"(node[\"amenity\"~\"restaurant|cafe|fast_food\"](around:{radius_m},{latitude},{longitude});"
        f"way[\"amenity\"~\"restaurant|cafe|fast_food\"](around:{radius_m},{latitude},{longitude}););"
        f"out center 20;"
    )

    try:
        with httpx.Client(timeout=4.5) as client:
            resp = client.post(
                "https://overpass-api.de/api/interpreter",
                data={"data": overpass_query},
                headers={"User-Agent": "FoodWise-AI-Recommender/1.0"},
            )
            resp.raise_for_status()
            elements = resp.json().get("elements", [])
    except Exception as exc:
        logger.info("Overpass lookup skipped/unavailable: %s", exc)
        return 0, (
            f"Showing closest FoodWise outlets sorted by distance from ({latitude:.3f}, {longitude:.3f})."
        )

    existing_names = {r.name.lower() for r in existing}
    added = 0
    rng = random.Random(int((latitude + longitude) * 1000))

    for el in elements:
        tags: Dict[str, str] = el.get("tags", {})
        name = (tags.get("name") or "").strip()
        if not name or name.lower() in existing_names:
            continue

        el_lat = el.get("lat") or el.get("center", {}).get("lat")
        el_lng = el.get("lon") or el.get("center", {}).get("lon")
        if el_lat is None or el_lng is None:
            continue

        cuisine = _map_osm_cuisine(tags.get("cuisine", ""), name)
        city_label = tags.get("addr:city") or tags.get("addr:suburb") or "Nearby Area"
        street = tags.get("addr:street") or city_label

        rest = Restaurant(
            name=name[:150],
            location=f"{street}, {city_label}"[:190],
            city=city_label[:90],
            latitude=float(el_lat),
            longitude=float(el_lng),
            cuisine=cuisine,
            average_rating=round(rng.uniform(4.0, 4.7), 2),
            price_range=rng.choice([140, 170, 200, 230]),
            description=f"Discovered near your current location ({cuisine}, OpenStreetMap).",
        )
        db.add(rest)
        db.flush()

        primary_pool = CUISINE_DISH_CATALOG[cuisine]
        secondary = CUISINE_LIST[(CUISINE_LIST.index(cuisine) + 1) % len(CUISINE_LIST)]
        secondary_pool = CUISINE_DISH_CATALOG[secondary]

        veg_picks = [d for d in primary_pool if d[2] == "Veg"][:2]
        vegan_picks = [d for d in primary_pool if d[2] == "Vegan"][:2]
        nonveg_picks = [d for d in primary_pool if d[2] == "Non-Veg"][:2]
        extra = [d for d in secondary_pool if d[2] in ("Veg", "Non-Veg")][:2]

        for dish in veg_picks + vegan_picks + nonveg_picks + extra:
            food_name, category, dietary_type, base_price, ingredients, mood_tags = dish
            db.add(
                FoodItem(
                    restaurant_id=rest.restaurant_id,
                    food_name=food_name,
                    category=category,
                    cuisine=cuisine,
                    price=base_price,
                    dietary_type=dietary_type,
                    ingredients=ingredients,
                    mood_tags=mood_tags,
                    image_url=resolve_food_image(food_name, cuisine, category),
                    average_rating=round(rng.uniform(3.9, 4.8), 2),
                )
            )

        existing_names.add(name.lower())
        added += 1
        if added >= 12:
            break

    if added > 0:
        db.commit()
        return added, f"Discovered {added} real surrounding outlets near your GPS location via OpenStreetMap!"

    return 0, f"Showing outlets around ({latitude:.3f}, {longitude:.3f}) sorted by distance."
