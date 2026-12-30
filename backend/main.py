"""FastAPI application entrypoint for FoodWise AI Food & Restaurant Recommendation System."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from backend.database.db import Base, SessionLocal, engine
from backend.database.seed import seed_database_if_empty
from backend.routes import (
    auth,
    favorites,
    food,
    interactions,
    preferences,
    ratings,
    recommendations,
    restaurants,
)
from backend.services.ml_service import ml_service


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    if "food_items" in inspector.get_table_names():
        cols = {c["name"] for c in inspector.get_columns("food_items")}
        if "image_url" not in cols:
            with engine.begin() as conn:
                conn.execute(text("ALTER TABLE food_items ADD COLUMN image_url VARCHAR(300) DEFAULT '/images/food/dosa.svg'"))
    db = SessionLocal()
    try:
        seed_database_if_empty(db)
        ml_service.refresh(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="FoodWise – AI Food & Restaurant Recommendation API",
    description="Personalized restaurant and dish recommendations powered by Content-Based, Collaborative (KNN), Semantic SVD+Ridge AI, and Free LLM Providers.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(restaurants.router)
app.include_router(food.router)
app.include_router(recommendations.router)
app.include_router(ratings.router)
app.include_router(favorites.router)
app.include_router(preferences.router)
app.include_router(interactions.router)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "FoodWise API", "ml_ready": ml_service.is_fitted}
