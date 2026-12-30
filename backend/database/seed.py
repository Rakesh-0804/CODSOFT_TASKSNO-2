"""Database seeding from generated FoodWise CSV datasets."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.models.models import (
    Favorite,
    FoodItem,
    Rating,
    Restaurant,
    User,
    UserInteraction,
    UserPreference,
)
from machine_learning.preprocessing import load_csv_datasets


def seed_database_if_empty(db: Session) -> bool:
    """Populate database tables from CSV datasets if empty or outdated (<740 dishes)."""
    existing_foods = db.query(FoodItem).count()
    if existing_foods >= 740:
        return False

    if existing_foods > 0:
        db.query(UserInteraction).delete()
        db.query(Favorite).delete()
        db.query(Rating).delete()
        db.query(FoodItem).delete()
        db.query(Restaurant).delete()
        db.query(UserPreference).delete()
        db.query(User).delete()
        db.commit()

    restaurants_df, food_df, users_df, ratings_df = load_csv_datasets()

    for _, row in restaurants_df.iterrows():
        db.add(
            Restaurant(
                restaurant_id=int(row["restaurant_id"]),
                name=str(row["name"]),
                location=str(row["location"]),
                city=str(row["city"]),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
                cuisine=str(row["cuisine"]),
                average_rating=float(row["average_rating"]),
                price_range=int(row["price_range"]),
                description=str(row.get("description", "")),
            )
        )
    db.flush()

    for _, row in food_df.iterrows():
        db.add(
            FoodItem(
                food_id=int(row["food_id"]),
                restaurant_id=int(row["restaurant_id"]),
                food_name=str(row["food_name"]),
                category=str(row["category"]),
                cuisine=str(row["cuisine"]),
                price=int(row["price"]),
                dietary_type=str(row["dietary_type"]),
                ingredients=str(row["ingredients"]),
                mood_tags=str(row.get("mood_tags", "comfort")),
                image_url=str(row.get("image_url", "/images/food/dosa.svg")),
                average_rating=float(row["average_rating"]),
            )
        )
    db.flush()

    for _, row in users_df.iterrows():
        uid = int(row["user_id"])
        db.add(
            User(
                user_id=uid,
                name=str(row["name"]),
                email=str(row["email"]),
                password_hash=str(row["password_hash"]),
                budget=int(row["budget"]),
                dietary_type=str(row["dietary_type"]),
                location=str(row["location"]),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
            )
        )
        db.add(
            UserPreference(
                user_id=uid,
                favourite_cuisine=str(row.get("favourite_cuisine", "South Indian")),
                budget_min=50,
                budget_max=int(row["budget"]),
                dietary_preference=str(row["dietary_type"]),
                favourite_dishes="Masala Dosa, Idli Vada Combo" if uid == 1 else "",
                location_name=str(row["location"]),
                latitude=float(row["latitude"]),
                longitude=float(row["longitude"]),
            )
        )
    db.flush()

    for _, row in ratings_df.iterrows():
        created_raw = str(row.get("created_at", ""))
        try:
            created_dt = datetime.fromisoformat(created_raw)
        except ValueError:
            created_dt = datetime.now(timezone.utc)
        db.add(
            Rating(
                rating_id=int(row["rating_id"]),
                user_id=int(row["user_id"]),
                food_id=int(row["food_id"]),
                rating=int(row["rating"]),
                review=str(row.get("review", "")),
                created_at=created_dt,
            )
        )

    first_foods = db.query(FoodItem).filter(FoodItem.cuisine == "South Indian").limit(3).all()
    for idx, f in enumerate(first_foods):
        if idx < 2:
            db.add(Favorite(user_id=1, restaurant_id=f.restaurant_id, food_id=f.food_id))
        db.add(UserInteraction(user_id=1, food_id=f.food_id, interaction_type="view"))

    db.commit()
    return True
