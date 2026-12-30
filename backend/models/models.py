"""SQLAlchemy ORM models for FoodWise."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from backend.database.db import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(120), nullable=False)
    email = Column(String(200), unique=True, index=True, nullable=False)
    password_hash = Column(String(256), nullable=False)
    budget = Column(Integer, default=200)
    dietary_type = Column(String(40), default="Veg")
    location = Column(String(120), default="Kurnool")
    latitude = Column(Float, default=15.8281)
    longitude = Column(Float, default=78.0373)
    created_at = Column(DateTime, default=_utcnow)

    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    ratings = relationship("Rating", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    interactions = relationship("UserInteraction", back_populates="user", cascade="all, delete-orphan")


class Restaurant(Base):
    __tablename__ = "restaurants"

    restaurant_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(160), nullable=False, index=True)
    location = Column(String(200), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    cuisine = Column(String(100), nullable=False, index=True)
    average_rating = Column(Float, default=4.2)
    price_range = Column(Integer, default=150)
    description = Column(Text, default="")

    food_items = relationship("FoodItem", back_populates="restaurant", cascade="all, delete-orphan")


class FoodItem(Base):
    __tablename__ = "food_items"

    food_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.restaurant_id"), nullable=False, index=True)
    food_name = Column(String(160), nullable=False, index=True)
    category = Column(String(80), nullable=False)
    cuisine = Column(String(100), nullable=False, index=True)
    price = Column(Integer, nullable=False)
    dietary_type = Column(String(40), nullable=False, index=True)
    ingredients = Column(Text, default="")
    mood_tags = Column(String(160), default="comfort")
    image_url = Column(String(300), default="/images/food/dosa.svg")
    average_rating = Column(Float, default=4.2)

    restaurant = relationship("Restaurant", back_populates="food_items")
    ratings = relationship("Rating", back_populates="food_item", cascade="all, delete-orphan")


class Rating(Base):
    __tablename__ = "ratings"

    rating_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    food_id = Column(Integer, ForeignKey("food_items.food_id"), nullable=False, index=True)
    rating = Column(Integer, nullable=False)
    review = Column(Text, default="")
    created_at = Column(DateTime, default=_utcnow)

    user = relationship("User", back_populates="ratings")
    food_item = relationship("FoodItem", back_populates="ratings")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    preference_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), unique=True, nullable=False, index=True)
    favourite_cuisine = Column(String(250), default="South Indian")
    budget_min = Column(Integer, default=50)
    budget_max = Column(Integer, default=200)
    dietary_preference = Column(String(40), default="Veg")
    favourite_dishes = Column(String(300), default="Masala Dosa, Idli Vada Combo")
    location_name = Column(String(120), default="Kurnool")
    latitude = Column(Float, default=15.8281)
    longitude = Column(Float, default=78.0373)

    user = relationship("User", back_populates="preferences")


class Favorite(Base):
    __tablename__ = "favorites"

    favorite_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.restaurant_id"), nullable=True)
    food_id = Column(Integer, ForeignKey("food_items.food_id"), nullable=True)
    created_at = Column(DateTime, default=_utcnow)

    user = relationship("User", back_populates="favorites")


class UserInteraction(Base):
    __tablename__ = "user_interactions"

    interaction_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    food_id = Column(Integer, ForeignKey("food_items.food_id"), nullable=False, index=True)
    interaction_type = Column(String(40), nullable=False)
    created_at = Column(DateTime, default=_utcnow)

    user = relationship("User", back_populates="interactions")
