"""Data loading, cleaning, feature engineering, and train/test splitting for FoodWise."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd

DATASET_DIR = Path(__file__).resolve().parent / "dataset"

DIETARY_COMPATIBILITY: Dict[str, set] = {
    "Vegan": {"Vegan"},
    "Veg": {"Veg", "Vegan"},
    "Non-Veg": {"Veg", "Vegan", "Non-Veg"},
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance between two coordinates in kilometers."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def clean_food_and_restaurants(
    restaurants_df: pd.DataFrame, food_df: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Validate and clean restaurant and food item dataframes without dropping valid records."""
    rest = restaurants_df.copy()
    food = food_df.copy()

    rest["name"] = rest["name"].fillna("Unknown Restaurant").astype(str)
    rest["location"] = rest["location"].fillna("Kurnool").astype(str)
    rest["city"] = rest.get("city", rest["location"]).fillna("Kurnool").astype(str)
    rest["cuisine"] = rest["cuisine"].fillna("South Indian").astype(str)
    rest["latitude"] = pd.to_numeric(rest["latitude"], errors="coerce").fillna(15.8281)
    rest["longitude"] = pd.to_numeric(rest["longitude"], errors="coerce").fillna(78.0373)
    rest["average_rating"] = pd.to_numeric(rest["average_rating"], errors="coerce").fillna(4.0)
    rest["price_range"] = pd.to_numeric(rest["price_range"], errors="coerce").fillna(150)

    food["food_name"] = food["food_name"].fillna("Chef Special").astype(str)
    food["category"] = food["category"].fillna("Main Course").astype(str)
    food["cuisine"] = food["cuisine"].fillna("South Indian").astype(str)
    food["dietary_type"] = food["dietary_type"].fillna("Veg").astype(str)
    food["ingredients"] = food["ingredients"].fillna("").astype(str)
    food["mood_tags"] = food.get("mood_tags", pd.Series([""] * len(food))).fillna("").astype(str)
    food["image_url"] = food.get("image_url", pd.Series(["/images/food/dosa.svg"] * len(food))).fillna("/images/food/dosa.svg").astype(str)
    median_price = float(pd.to_numeric(food["price"], errors="coerce").median() or 120.0)
    food["price"] = pd.to_numeric(food["price"], errors="coerce").fillna(median_price).clip(lower=10)
    food["average_rating"] = pd.to_numeric(food["average_rating"], errors="coerce").fillna(4.0)

    food["feature_text"] = (
        (food["food_name"] + " ") * 2
        + (food["cuisine"] + " ") * 2
        + food["category"]
        + " "
        + food["dietary_type"]
        + " "
        + food["ingredients"].str.replace(",", " ", regex=False)
        + " "
        + food["mood_tags"]
    ).str.lower()

    rest_cols = rest[
        ["restaurant_id", "name", "location", "city", "latitude", "longitude", "average_rating"]
    ].rename(
        columns={
            "name": "restaurant_name",
            "location": "restaurant_location",
            "average_rating": "restaurant_rating",
        }
    )
    food_enriched = food.merge(rest_cols, on="restaurant_id", how="left")
    return rest, food_enriched


def clean_ratings(ratings_df: pd.DataFrame) -> pd.DataFrame:
    """Clean and validate ratings dataframe."""
    if ratings_df.empty:
        return pd.DataFrame(columns=["rating_id", "user_id", "food_id", "rating", "review", "created_at"])

    df = ratings_df.copy()
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df = df.dropna(subset=["user_id", "food_id", "rating"])
    df = df[(df["rating"] >= 1) & (df["rating"] <= 5)]
    df["user_id"] = df["user_id"].astype(int)
    df["food_id"] = df["food_id"].astype(int)
    df["rating"] = df["rating"].astype(float)
    df["review"] = df.get("review", pd.Series([""] * len(df))).fillna("").astype(str)
    if "created_at" in df.columns:
        df["created_at"] = df["created_at"].fillna("").astype(str)
    else:
        df["created_at"] = ""
    df = df.sort_values("created_at").drop_duplicates(subset=["user_id", "food_id"], keep="last")
    return df.reset_index(drop=True)


def load_csv_datasets(
    dataset_dir: Path = DATASET_DIR,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load CSV datasets from disk, generating them first if missing."""
    required = ["restaurants.csv", "food_items.csv", "users.csv", "ratings.csv"]
    if not all((dataset_dir / f).exists() for f in required):
        from machine_learning.dataset.generate_dataset import generate_all_datasets

        generate_all_datasets(dataset_dir)

    restaurants = pd.read_csv(dataset_dir / "restaurants.csv")
    food_items = pd.read_csv(dataset_dir / "food_items.csv")
    users = pd.read_csv(dataset_dir / "users.csv")
    ratings = pd.read_csv(dataset_dir / "ratings.csv")
    return restaurants, food_items, users, ratings


def train_test_split_ratings(
    ratings_df: pd.DataFrame, test_ratio: float = 0.2, min_user_ratings: int = 5
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Chronological per-user holdout split to prevent leakage."""
    train_parts: List[pd.DataFrame] = []
    test_parts: List[pd.DataFrame] = []

    for _, grp in ratings_df.groupby("user_id"):
        grp_sorted = grp.sort_values("created_at")
        if len(grp_sorted) < min_user_ratings:
            train_parts.append(grp_sorted)
            continue
        n_test = max(1, int(round(len(grp_sorted) * test_ratio)))
        train_parts.append(grp_sorted.iloc[:-n_test])
        test_parts.append(grp_sorted.iloc[-n_test:])

    train_df = pd.concat(train_parts, ignore_index=True) if train_parts else ratings_df.iloc[0:0]
    test_df = pd.concat(test_parts, ignore_index=True) if test_parts else ratings_df.iloc[0:0]
    return train_df, test_df


def is_dietary_allowed(
    user_dietary: Optional[str], item_dietary: str, exact: bool = False
) -> bool:
    """Hard filter check for dietary compatibility (with optional exact match for filter UI)."""
    if not user_dietary or user_dietary.lower() == "all":
        return True
    if exact and user_dietary == "Non-Veg":
        return item_dietary == "Non-Veg"
    allowed = DIETARY_COMPATIBILITY.get(user_dietary, {"Veg", "Vegan", "Non-Veg"})
    return item_dietary in allowed
