"""Hybrid Recommendation Engine combining Content-Based, Collaborative, Semantic SVD+Ridge AI, Budget, and Location."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from machine_learning.collaborative import CollaborativeRecommender
from machine_learning.content_based import ContentBasedRecommender
from machine_learning.preprocessing import (
    clean_food_and_restaurants,
    clean_ratings,
    haversine_km,
    is_dietary_allowed,
)
from machine_learning.semantic_ai import CombinatorialPossibilityAnalyzer, SemanticAffinityAI


class HybridRecommender:
    """Personalized Hybrid Food & Restaurant Recommendation Engine."""

    def __init__(
        self,
        taste_weight: float = 0.35,
        collab_weight: float = 0.25,
        semantic_weight: float = 0.15,
        budget_weight: float = 0.125,
        location_weight: float = 0.125,
    ) -> None:
        self.taste_weight = taste_weight
        self.collab_weight = collab_weight
        self.semantic_weight = semantic_weight
        self.budget_weight = budget_weight
        self.location_weight = location_weight

        self.content_model = ContentBasedRecommender()
        self.collab_model = CollaborativeRecommender()
        self.semantic_model = SemanticAffinityAI()
        self.restaurants_df: pd.DataFrame = pd.DataFrame()
        self.food_df: pd.DataFrame = pd.DataFrame()
        self.ratings_df: pd.DataFrame = pd.DataFrame()
        self.last_profile_keywords: List[str] = []

    def fit(
        self,
        restaurants_df: pd.DataFrame,
        food_df: pd.DataFrame,
        ratings_df: pd.DataFrame,
    ) -> "HybridRecommender":
        """Fit Content-Based TF-IDF, Collaborative KNN, and Semantic TruncatedSVD models."""
        self.restaurants_df, self.food_df = clean_food_and_restaurants(restaurants_df, food_df)
        self.ratings_df = clean_ratings(ratings_df)

        self.content_model.fit(self.food_df)
        self.collab_model.fit(self.ratings_df, self.food_df["food_id"].tolist())
        self.semantic_model.fit(self.food_df, self.content_model.tfidf_matrix)
        return self

    @staticmethod
    def _budget_score(price: float, budget_max: float) -> float:
        if budget_max <= 0:
            return 1.0
        if price <= budget_max:
            return 1.0
        over_ratio = (price - budget_max) / max(budget_max, 1.0)
        return float(max(0.0, math.exp(-3.0 * over_ratio)))

    @staticmethod
    def _location_score(distance_km: Optional[float]) -> float:
        if distance_km is None:
            return 0.65
        return float(max(0.05, math.exp(-distance_km / 12.0)))

    def recommend_with_context(
        self,
        user_id: Optional[int] = None,
        dietary_preference: Optional[str] = None,
        strict_dietary_exact: bool = False,
        budget_max: Optional[float] = None,
        favourite_cuisines: Optional[str] = None,
        favourite_dishes: Optional[str] = None,
        user_lat: Optional[float] = None,
        user_lng: Optional[float] = None,
        city: Optional[str] = None,
        mood: Optional[str] = None,
        cuisine_filter: Optional[str] = None,
        max_distance_km: Optional[float] = None,
        strict_budget: bool = False,
        top_k: int = 16,
        exclude_rated: bool = False,
        sort_by: str = "score",
    ) -> Tuple[List[Dict[str, Any]], Dict[str, Any], List[str]]:
        """Generate ranked recommendations plus combinatorial possibilities and extracted taste keywords."""
        if self.food_df.empty:
            return [], {}, []

        user_ratings = (
            self.ratings_df[self.ratings_df["user_id"] == user_id]
            if user_id is not None and not self.ratings_df.empty
            else pd.DataFrame(columns=self.ratings_df.columns)
        )
        rated_food_ids = set(user_ratings["food_id"].tolist()) if not user_ratings.empty else set()

        taste_scores, profile_keywords = self.content_model.score_items_for_user(
            user_ratings=user_ratings,
            favourite_cuisines=favourite_cuisines,
            favourite_dishes=favourite_dishes,
            mood=mood,
            cuisine_filter=cuisine_filter,
            dietary_preference=dietary_preference,
        )
        self.last_profile_keywords = profile_keywords

        semantic_scores = self.semantic_model.score_and_predict_for_user(
            user_ratings=user_ratings,
            fallback_taste_scores=taste_scores,
        )

        is_cold_start = user_id is None or len(user_ratings) < 2
        if not is_cold_start and user_id in self.collab_model.user_id_to_idx:
            collab_scores = self.collab_model.score_items_for_user(user_id)
        else:
            collab_scores = np.clip((self.food_df["average_rating"].to_numpy() - 1.0) / 4.0, 0.0, 1.0)

        candidates: List[Dict[str, Any]] = []
        diet_city_pool: List[Dict[str, Any]] = []
        eff_budget = float(budget_max) if budget_max and budget_max > 0 else 250.0

        for idx, row in self.food_df.iterrows():
            fid = int(row["food_id"])
            if exclude_rated and fid in rated_food_ids:
                continue

            if not is_dietary_allowed(
                dietary_preference, str(row["dietary_type"]), exact=strict_dietary_exact
            ):
                continue

            if city and city.lower() != "all":
                if city.lower() not in str(row.get("city", "")).lower():
                    continue

            price = float(row["price"])
            distance_km: Optional[float] = None
            if user_lat is not None and user_lng is not None:
                distance_km = haversine_km(
                    user_lat,
                    user_lng,
                    float(row["latitude"]),
                    float(row["longitude"]),
                )
                if max_distance_km is not None and distance_km > max_distance_km:
                    continue

            t_score = float(taste_scores[idx])
            c_score = float(collab_scores[idx])
            s_score = float(semantic_scores[idx])
            b_score = self._budget_score(price, eff_budget)
            l_score = self._location_score(distance_km)

            intent_bonus = 0.0
            if mood and mood.lower() != "all" and mood.lower() in str(row.get("mood_tags", "")).lower():
                intent_bonus += 0.05
            if favourite_cuisines and str(row["cuisine"]).lower() in favourite_cuisines.lower():
                intent_bonus += 0.04

            final_score = min(
                1.0,
                self.taste_weight * t_score
                + self.collab_weight * c_score
                + self.semantic_weight * s_score
                + self.budget_weight * b_score
                + self.location_weight * l_score
                + intent_bonus,
            )

            reasons: List[str] = []
            if mood and mood.lower() != "all" and mood.lower() in str(row.get("mood_tags", "")).lower():
                reasons.append(f"Great for a {mood.lower()} mood")
            if dietary_preference and dietary_preference.lower() != "all":
                if row["dietary_type"] == dietary_preference:
                    reasons.append(f"{dietary_preference} pick matching your filter")
            if favourite_cuisines and str(row["cuisine"]).lower() in favourite_cuisines.lower():
                reasons.append(f"Matches your {row['cuisine']} preferences")
            elif s_score >= 0.72:
                reasons.append("High Semantic AI affinity for your taste profile")
            elif t_score >= 0.7:
                reasons.append("Similar to your highly rated dishes")
            if not is_cold_start and c_score >= 0.72:
                reasons.append("Loved by users with similar taste")
            if budget_max and price <= budget_max:
                reasons.append(f"Fits your ₹{int(budget_max):,} budget")
            if distance_km is not None and distance_km <= 5.0:
                reasons.append(f"Only {distance_km} km away")
            if not reasons:
                reasons.append(f"Top-rated {row['cuisine']} pick ({row['average_rating']}/5)")

            item_dict = {
                "food_id": fid,
                "food_name": str(row["food_name"]),
                "restaurant_id": int(row["restaurant_id"]),
                "restaurant": str(row.get("restaurant_name", "")),
                "restaurant_location": str(row.get("restaurant_location", "")),
                "city": str(row.get("city", "")),
                "category": str(row["category"]),
                "cuisine": str(row["cuisine"]),
                "price": int(round(price)),
                "dietary_type": str(row["dietary_type"]),
                "ingredients": str(row["ingredients"]),
                "mood_tags": str(row.get("mood_tags", "")),
                "image_url": str(row.get("image_url", "/images/food/dosa.svg")),
                "average_rating": float(row["average_rating"]),
                "distance_km": distance_km,
                "taste_score": round(t_score, 4),
                "collaborative_score": round(c_score, 4),
                "semantic_score": round(s_score, 4),
                "budget_score": round(b_score, 4),
                "location_score": round(l_score, 4),
                "recommendation_score": round(final_score, 4),
                "reason": reasons[0],
                "reasons": reasons,
            }
            diet_city_pool.append(item_dict)

            # Active cuisine / mood / strict_budget filter for primary list
            if cuisine_filter and cuisine_filter.lower() != "all":
                if cuisine_filter.lower() not in str(row["cuisine"]).lower():
                    continue
            if mood and mood.lower() != "all":
                mood_l = mood.lower()
                if mood_l not in str(row.get("mood_tags", "")).lower() and mood_l not in str(row["food_name"]).lower():
                    continue
            if strict_budget and budget_max and price > budget_max:
                continue

            candidates.append(item_dict)

        def _sort_key(item: Dict[str, Any]):
            if sort_by == "distance":
                return (item["distance_km"] if item["distance_km"] is not None else 9999.0, -item["recommendation_score"])
            if sort_by == "price":
                return (item["price"], -item["recommendation_score"])
            return (-item["recommendation_score"],)

        candidates.sort(key=_sort_key)
        diet_city_pool.sort(key=lambda x: x["recommendation_score"], reverse=True)

        possibilities = CombinatorialPossibilityAnalyzer.build_possibilities(
            candidates=candidates,
            all_compatible=diet_city_pool,
            budget_max=eff_budget,
            selected_cuisines=cuisine_filter if (cuisine_filter and cuisine_filter != "all") else favourite_cuisines,
        )

        return candidates[:top_k], possibilities, profile_keywords

    def recommend(
        self,
        user_id: Optional[int] = None,
        dietary_preference: Optional[str] = None,
        strict_dietary_exact: bool = False,
        budget_max: Optional[float] = None,
        favourite_cuisines: Optional[str] = None,
        favourite_dishes: Optional[str] = None,
        user_lat: Optional[float] = None,
        user_lng: Optional[float] = None,
        city: Optional[str] = None,
        mood: Optional[str] = None,
        cuisine_filter: Optional[str] = None,
        max_distance_km: Optional[float] = None,
        strict_budget: bool = False,
        top_k: int = 16,
        exclude_rated: bool = False,
        sort_by: str = "score",
    ) -> List[Dict[str, Any]]:
        """Generate ranked food recommendations."""
        recs, _, _ = self.recommend_with_context(
            user_id=user_id,
            dietary_preference=dietary_preference,
            strict_dietary_exact=strict_dietary_exact,
            budget_max=budget_max,
            favourite_cuisines=favourite_cuisines,
            favourite_dishes=favourite_dishes,
            user_lat=user_lat,
            user_lng=user_lng,
            city=city,
            mood=mood,
            cuisine_filter=cuisine_filter,
            max_distance_km=max_distance_km,
            strict_budget=strict_budget,
            top_k=top_k,
            exclude_rated=exclude_rated,
            sort_by=sort_by,
        )
        return recs

    def predict_pure_ml_rating(self, user_id: int, food_id: int, alpha: float = 0.6) -> float:
        """Predict 1-5 rating via pure ML hybrid (0.6*Content + 0.4*Collaborative)."""
        user_ratings = self.ratings_df[self.ratings_df["user_id"] == user_id]
        user_mean = float(user_ratings["rating"].mean()) if not user_ratings.empty else self.collab_model.global_mean
        cb_pred = self.content_model.predict_rating(user_ratings, food_id, user_mean=user_mean)
        cf_pred = self.collab_model.predict_single_rating(user_id, food_id)
        return float(np.clip(alpha * cb_pred + (1.0 - alpha) * cf_pred, 1.0, 5.0))

    def get_similar_foods(self, food_id: int, top_k: int = 6) -> List[Dict[str, Any]]:
        """Return distinct similar dishes with metadata."""
        pairs = self.content_model.get_similar_items(food_id, top_k=len(self.food_df))
        if not pairs:
            return []
        food_lookup = self.food_df.set_index("food_id")
        target_name = str(food_lookup.loc[food_id]["food_name"]) if food_id in food_lookup.index else ""
        seen_names = {target_name}
        results: List[Dict[str, Any]] = []
        for sim_id, sim_score in pairs:
            if sim_id not in food_lookup.index:
                continue
            row = food_lookup.loc[sim_id]
            dish_name = str(row["food_name"])
            if dish_name in seen_names:
                continue
            seen_names.add(dish_name)
            results.append(
                {
                    "food_id": int(sim_id),
                    "food_name": dish_name,
                    "restaurant_id": int(row["restaurant_id"]),
                    "restaurant": str(row.get("restaurant_name", "")),
                    "cuisine": str(row["cuisine"]),
                    "price": int(round(float(row["price"]))),
                    "dietary_type": str(row["dietary_type"]),
                    "image_url": str(row.get("image_url", "/images/food/dosa.svg")),
                    "average_rating": float(row["average_rating"]),
                    "similarity_score": round(sim_score, 4),
                }
            )
            if len(results) >= top_k:
                break
        return results
