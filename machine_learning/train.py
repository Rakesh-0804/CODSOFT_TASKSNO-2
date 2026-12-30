"""Training and artifact export script for FoodWise ML & Semantic AI pipeline."""

from __future__ import annotations

import json
import pickle
from pathlib import Path

from machine_learning.dataset.generate_dataset import generate_all_datasets
from machine_learning.evaluation import evaluate_models
from machine_learning.hybrid import HybridRecommender
from machine_learning.preprocessing import load_csv_datasets

ARTIFACTS_DIR = Path(__file__).resolve().parent / "artifacts"


def train_and_save() -> None:
    """Generate dataset if needed, fit HybridRecommender, persist model, and run evaluation."""
    generate_all_datasets()
    restaurants_df, food_df, _, ratings_df = load_csv_datasets()

    recommender = HybridRecommender().fit(restaurants_df, food_df, ratings_df)

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    model_path = ARTIFACTS_DIR / "hybrid_recommender.pkl"
    with open(model_path, "wb") as f:
        pickle.dump(recommender, f)

    report = evaluate_models(k=5)
    print(f"Saved trained HybridRecommender to {model_path}")
    print("Evaluation Summary:")
    print(json.dumps(report["models"], indent=2))


if __name__ == "__main__":
    train_and_save()
