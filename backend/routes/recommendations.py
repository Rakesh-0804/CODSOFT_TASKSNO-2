"""Personalized ML & Free AI recommendation routes, AI Food Assistant, and evaluation metrics."""

from __future__ import annotations

import json
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.schemas.schemas import AssistantQuery, RecommendationResponse
from backend.services.ai_provider import free_ai_provider
from backend.services.ml_service import ml_service
from machine_learning.evaluation import REPORT_PATH, evaluate_models

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("/ai/providers")
def ai_providers() -> dict:
    """List active and configurable free AI models (Local Semantic AI, Ollama, Hugging Face, Groq, Gemini)."""
    return free_ai_provider.get_provider_status()


@router.get("/similar")
def similar_foods(
    food_id: int = Query(...),
    top_k: int = Query(default=6, ge=1, le=20),
    db: Session = Depends(get_db),
) -> dict:
    items = ml_service.get_similar_foods(db=db, food_id=food_id, top_k=top_k)
    return {"food_id": food_id, "similar_foods": items}


@router.get("/metrics/evaluation")
def evaluation_metrics(refresh: bool = Query(default=False)) -> dict:
    if refresh or not REPORT_PATH.exists():
        return evaluate_models(k=5)
    with open(REPORT_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@router.post("/assistant")
def ai_food_assistant(payload: AssistantQuery, db: Session = Depends(get_db)) -> dict:
    return ml_service.answer_assistant_query(
        db=db,
        query=payload.query,
        user_id=payload.user_id,
        lat=payload.latitude,
        lng=payload.longitude,
        use_llm=payload.use_llm,
    )


@router.get("/similar-users/{user_id}")
def similar_users(
    user_id: int,
    top_k: int = Query(default=4, ge=1, le=10),
    db: Session = Depends(get_db),
) -> dict:
    return {"user_id": user_id, "similar_users": ml_service.get_similar_users(db, user_id, top_k=top_k)}


@router.get("/{user_id}", response_model=RecommendationResponse)
def personalized_recommendations(
    user_id: int,
    mood: Optional[str] = Query(default=None),
    cuisine: Optional[str] = Query(default=None),
    city: Optional[str] = Query(default=None),
    budget_max: Optional[float] = Query(default=None),
    dietary: Optional[str] = Query(default=None),
    latitude: Optional[float] = Query(default=None),
    longitude: Optional[float] = Query(default=None),
    max_distance_km: Optional[float] = Query(default=None),
    strict_budget: bool = Query(default=False),
    strict_dietary_exact: bool = Query(default=False),
    sort_by: str = Query(default="score", pattern="^(score|distance|price)$"),
    use_live_gps: bool = Query(default=False),
    use_llm: bool = Query(default=False),
    algorithm: str = Query(default="hybrid", pattern="^(hybrid|content|collaborative|semantic|ml_60_40)$"),
    exclude_rated: bool = Query(default=False),
    top_k: int = Query(default=16, ge=1, le=60),
    db: Session = Depends(get_db),
) -> dict:
    return ml_service.recommend_for_user(
        db=db,
        user_id=user_id,
        mood=mood,
        cuisine=cuisine,
        city=city,
        budget_max=budget_max,
        dietary=dietary,
        lat=latitude,
        lng=longitude,
        max_distance_km=max_distance_km,
        strict_budget=strict_budget,
        strict_dietary_exact=strict_dietary_exact,
        sort_by=sort_by,
        use_live_gps=use_live_gps,
        allow_external_llm=use_llm,
        top_k=top_k,
        algorithm=algorithm,
        exclude_rated=exclude_rated,
    )
