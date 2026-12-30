"""Local Semantic AI Models (TruncatedSVD Latent Embeddings + Ridge Affinity Predictor) & Combinatorial Possibility Analyzer."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.linear_model import Ridge
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize


class SemanticAffinityAI:
    """
    Combines TruncatedSVD latent semantic embeddings over dish text features with
    per-user Ridge regression preference prediction (100% free, local, zero-key AI).
    """

    def __init__(self, n_components: int = 16) -> None:
        self.n_components = n_components
        self.svd: Optional[TruncatedSVD] = None
        self.dish_embeddings: Optional[np.ndarray] = None
        self.food_df: pd.DataFrame = pd.DataFrame()
        self.food_id_to_idx: Dict[int, int] = {}

    def fit(self, food_df: pd.DataFrame, tfidf_matrix) -> "SemanticAffinityAI":
        """Fit TruncatedSVD latent semantic space over dish TF-IDF vectors."""
        self.food_df = food_df.reset_index(drop=True).copy()
        self.food_id_to_idx = {
            int(fid): idx for idx, fid in enumerate(self.food_df["food_id"].tolist())
        }
        if tfidf_matrix is None or tfidf_matrix.shape[0] < 2:
            self.dish_embeddings = None
            return self

        n_comp = min(self.n_components, tfidf_matrix.shape[0] - 1, tfidf_matrix.shape[1] - 1)
        n_comp = max(2, n_comp)
        self.svd = TruncatedSVD(n_components=n_comp, random_state=42)
        raw_emb = self.svd.fit_transform(tfidf_matrix)
        self.dish_embeddings = normalize(raw_emb)
        return self

    def score_and_predict_for_user(
        self,
        user_ratings: pd.DataFrame,
        fallback_taste_scores: np.ndarray,
    ) -> np.ndarray:
        """
        Train a Ridge regression preference model on the user's latent dish embeddings
        when >= 3 ratings exist; otherwise use cosine similarity in SVD latent space.
        """
        n_items = len(self.food_df)
        if self.dish_embeddings is None or n_items == 0:
            return fallback_taste_scores

        if user_ratings.empty:
            return fallback_taste_scores

        valid_rows = [
            (self.food_id_to_idx[int(r["food_id"])], float(r["rating"]))
            for _, r in user_ratings.iterrows()
            if int(r["food_id"]) in self.food_id_to_idx
        ]
        if len(valid_rows) < 3:
            # Latent cosine centroid
            weighted = np.zeros((1, self.dish_embeddings.shape[1]), dtype=np.float64)
            for idx, rating in valid_rows:
                weighted += (rating - 2.5) * self.dish_embeddings[idx : idx + 1]
            if np.linalg.norm(weighted) == 0:
                return fallback_taste_scores
            sims = cosine_similarity(weighted, self.dish_embeddings).ravel()
            return np.clip((sims + 1.0) / 2.0, 0.0, 1.0)

        X_train = np.vstack([self.dish_embeddings[idx] for idx, _ in valid_rows])
        y_train = np.array([rating for _, rating in valid_rows], dtype=np.float64)

        reg = Ridge(alpha=1.2)
        reg.fit(X_train, y_train)
        preds = np.clip(reg.predict(self.dish_embeddings), 1.0, 5.0)
        return np.clip((preds - 1.0) / 4.0, 0.0, 1.0)


class CombinatorialPossibilityAnalyzer:
    """
    Explores all combinatorial possibilities from a customer's given options:
    - Multi-course meal combos that fit together inside the budget
    - Cross-cuisine flavour bridges (different cuisine, high latent similarity)
    - Smart value & group feast possibilities
    """

    @staticmethod
    def build_possibilities(
        candidates: List[Dict[str, Any]],
        all_compatible: List[Dict[str, Any]],
        budget_max: float,
        selected_cuisines: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Generate structured combinatorial possibilities across all matching options."""
        # 1. Multi-course meal combos within budget (e.g., Main/Breakfast + Dessert/Beverage/Soup/Starter)
        mains = [
            c
            for c in candidates
            if c["category"] in {"Main Course", "Breakfast", "Biryani", "Pizza", "Pasta", "Noodles", "Rice", "Burger", "Wrap", "Bowl", "Thali"}
        ][:12]
        sides_sweets = [
            c
            for c in all_compatible
            if c["category"] in {"Dessert", "Beverage", "Soup", "Salad", "Sides", "Starter"}
        ][:16]

        meal_combos: List[Dict[str, Any]] = []
        seen_combo_keys = set()
        for main in mains:
            for side in sides_sweets:
                if main["food_id"] == side["food_id"]:
                    continue
                total_price = main["price"] + side["price"]
                if total_price > budget_max:
                    continue
                combo_key = tuple(sorted([main["food_name"], side["food_name"]]))
                if combo_key in seen_combo_keys:
                    continue
                seen_combo_keys.add(combo_key)
                same_outlet = main["restaurant_id"] == side["restaurant_id"]
                combo_score = round(
                    (main["recommendation_score"] * 0.6 + side["recommendation_score"] * 0.4)
                    + (0.05 if same_outlet else 0.0),
                    4,
                )
                meal_combos.append(
                    {
                        "title": f"{main['food_name']} + {side['food_name']}",
                        "items": [
                            {
                                "food_id": main["food_id"],
                                "food_name": main["food_name"],
                                "restaurant": main["restaurant"],
                                "price": main["price"],
                                "dietary_type": main["dietary_type"],
                                "image_url": main.get("image_url"),
                            },
                            {
                                "food_id": side["food_id"],
                                "food_name": side["food_name"],
                                "restaurant": side["restaurant"],
                                "price": side["price"],
                                "dietary_type": side["dietary_type"],
                                "image_url": side.get("image_url"),
                            },
                        ],
                        "total_price": total_price,
                        "budget_remaining": max(0, int(budget_max - total_price)),
                        "same_outlet": same_outlet,
                        "combo_score": min(1.0, combo_score),
                    }
                )
                if len(meal_combos) >= 18:
                    break
            if len(meal_combos) >= 18:
                break

        meal_combos.sort(key=lambda x: (x["same_outlet"], x["combo_score"]), reverse=True)

        # 2. Cross-cuisine flavour bridges (different cuisine than saved preference, high taste/semantic score)
        fav_lower = (selected_cuisines or "").lower()
        cross_cuisine_picks = [
            c
            for c in all_compatible
            if c["cuisine"].lower() not in fav_lower
            and c["taste_score"] >= 0.45
        ][:6]

        # 3. Best value-for-money picks (high rating, low price)
        value_picks = sorted(
            [c for c in all_compatible if c["price"] <= budget_max],
            key=lambda c: (c["average_rating"] / max(c["price"], 30)) * 100,
            reverse=True,
        )[:6]

        # 4. Group / Catering feast options (when budget >= 1000)
        feast_picks = [
            c
            for c in all_compatible
            if c["category"] in {"Party Pack", "Catering"} and c["price"] <= budget_max
        ][:6]

        # 5. Breakdown counts across cuisines and dietary types from all_compatible
        cuisine_breakdown: Dict[str, int] = {}
        dietary_breakdown: Dict[str, int] = {}
        mood_breakdown: Dict[str, int] = {}
        for c in all_compatible:
            cuisine_breakdown[c["cuisine"]] = cuisine_breakdown.get(c["cuisine"], 0) + 1
            dietary_breakdown[c["dietary_type"]] = dietary_breakdown.get(c["dietary_type"], 0) + 1
            for m in str(c.get("mood_tags", "")).split():
                mood_breakdown[m] = mood_breakdown.get(m, 0) + 1

        return {
            "meal_combos": meal_combos[:6],
            "cross_cuisine_discoveries": cross_cuisine_picks,
            "best_value_picks": value_picks,
            "group_feast_options": feast_picks,
            "possibility_counts": {
                "total_single_dishes": len(all_compatible),
                "total_meal_combos_within_budget": len(meal_combos),
                "by_cuisine": cuisine_breakdown,
                "by_dietary": dietary_breakdown,
                "by_mood": mood_breakdown,
            },
        }
