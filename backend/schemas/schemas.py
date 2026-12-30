"""Pydantic request and response schemas for FoodWise API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    budget: int = Field(default=1000, ge=30, le=100000)
    dietary_type: str = Field(default="Veg")
    favourite_cuisine: str = Field(default="South Indian")
    location: str = Field(default="Kurnool")
    latitude: float = Field(default=15.8281)
    longitude: float = Field(default=78.0373)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class PreferenceUpdate(BaseModel):
    favourite_cuisine: Optional[str] = None
    budget_min: Optional[int] = Field(default=None, ge=0, le=100000)
    budget_max: Optional[int] = Field(default=None, ge=30, le=100000)
    dietary_preference: Optional[str] = None
    favourite_dishes: Optional[str] = None
    location_name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class PreferenceOut(BaseModel):
    preference_id: int
    user_id: int
    favourite_cuisine: str
    budget_min: int
    budget_max: int
    dietary_preference: str
    favourite_dishes: str
    location_name: str
    latitude: float
    longitude: float

    model_config = {"from_attributes": True}


class UserOut(BaseModel):
    user_id: int
    name: str
    email: str
    budget: int
    dietary_type: str
    location: str
    latitude: float
    longitude: float
    preferences: Optional[PreferenceOut] = None

    model_config = {"from_attributes": True}


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class RatingCreate(BaseModel):
    food_id: int
    rating: int = Field(..., ge=1, le=5)
    review: str = Field(default="", max_length=500)


class FavoriteCreate(BaseModel):
    restaurant_id: Optional[int] = None
    food_id: Optional[int] = None


class InteractionCreate(BaseModel):
    food_id: int
    interaction_type: str = Field(default="view", pattern="^(view|click|favorite)$")


class AssistantQuery(BaseModel):
    query: str = Field(..., min_length=2, max_length=300)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    user_id: Optional[int] = None
    use_llm: bool = True


class RecommendationItem(BaseModel):
    food_id: int
    food_name: str
    restaurant_id: int
    restaurant: str
    restaurant_location: str
    city: str
    category: str
    cuisine: str
    price: int
    dietary_type: str
    ingredients: str
    mood_tags: str
    image_url: Optional[str] = None
    average_rating: float
    distance_km: Optional[float] = None
    taste_score: float
    collaborative_score: float
    semantic_score: float = 0.0
    budget_score: float
    location_score: float
    recommendation_score: float
    reason: str
    reasons: List[str] = []


class RecommendationResponse(BaseModel):
    user_id: int
    algorithm: str = "hybrid"
    filters_applied: Dict[str, Any] = {}
    ai_analysis: Optional[Dict[str, Any]] = None
    possibilities: Optional[Dict[str, Any]] = None
    recommendations: List[RecommendationItem]
