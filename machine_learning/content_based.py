"""Content-Based Filtering engine using TF-IDF Vectorizer and Cosine Similarity."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ContentBasedRecommender:
    """Recommends dishes based on TF-IDF textual features and user taste profile."""

    def __init__(self, max_features: int = 1500) -> None:
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=max_features,
        )
        self.food_df: pd.DataFrame = pd.DataFrame()
        self.tfidf_matrix = None
        self.item_similarity_matrix: Optional[np.ndarray] = None
        self.food_id_to_idx: Dict[int, int] = {}

    def fit(self, food_df: pd.DataFrame) -> "ContentBasedRecommender":
        """Fit TF-IDF vectorizer on enriched food items and compute item-item similarity."""
        self.food_df = food_df.reset_index(drop=True).copy()
        self.food_id_to_idx = {
            int(fid): idx for idx, fid in enumerate(self.food_df["food_id"].tolist())
        }
        corpus = self.food_df["feature_text"].fillna("").tolist()
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus)
        self.item_similarity_matrix = cosine_similarity(self.tfidf_matrix)
        return self

    def get_similar_items(self, food_id: int, top_k: int = 6) -> List[Tuple[int, float]]:
        """Return top-k most similar food_ids."""
        if self.item_similarity_matrix is None or food_id not in self.food_id_to_idx:
            return []
        idx = self.food_id_to_idx[food_id]
        sims = self.item_similarity_matrix[idx]
        ordered = np.argsort(-sims)
        results: List[Tuple[int, float]] = []
        for other_idx in ordered:
            if other_idx == idx:
                continue
            other_id = int(self.food_df.iloc[other_idx]["food_id"])
            results.append((other_id, float(np.clip(sims[other_idx], 0.0, 1.0))))
            if len(results) >= top_k:
                break
        return results

    def build_user_profile_vector(
        self,
        user_ratings: pd.DataFrame,
        favourite_cuisines: Optional[str] = None,
        favourite_dishes: Optional[str] = None,
        mood: Optional[str] = None,
        cuisine_filter: Optional[str] = None,
        dietary_preference: Optional[str] = None,
    ) -> Optional[np.ndarray]:
        """Construct a dense user taste vector in TF-IDF space from ratings and active preferences."""
        if self.tfidf_matrix is None:
            return None

        n_features = self.tfidf_matrix.shape[1]
        profile = np.zeros((1, n_features), dtype=np.float64)
        has_signal = False

        if not user_ratings.empty:
            for _, row in user_ratings.iterrows():
                fid = int(row["food_id"])
                if fid not in self.food_id_to_idx:
                    continue
                idx = self.food_id_to_idx[fid]
                rating = float(row["rating"])
                weight = rating - 2.5
                if abs(weight) > 0:
                    profile += weight * self.tfidf_matrix[idx].toarray()
                    has_signal = True

        pref_tokens: List[str] = []
        if favourite_cuisines:
            pref_tokens.extend([favourite_cuisines] * 2)
        if favourite_dishes:
            pref_tokens.extend([favourite_dishes] * 2)
        if mood and mood.lower() != "all":
            pref_tokens.extend([mood] * 4)
        if cuisine_filter and cuisine_filter.lower() != "all":
            pref_tokens.extend([cuisine_filter] * 4)
        if dietary_preference and dietary_preference.lower() != "all":
            pref_tokens.extend([dietary_preference] * 2)

        if pref_tokens:
            pref_vec = self.vectorizer.transform([" ".join(pref_tokens).lower()]).toarray()
            pref_weight = 1.6 if not has_signal else 0.75
            profile += pref_weight * pref_vec
            has_signal = True

        if not has_signal:
            return None

        norm = np.linalg.norm(profile)
        if norm > 0:
            profile = profile / norm
        return profile

    def get_top_profile_keywords(self, profile: Optional[np.ndarray], top_k: int = 8) -> List[str]:
        """Extract top positive taste keywords from the user's TF-IDF profile vector."""
        if profile is None or not hasattr(self.vectorizer, "get_feature_names_out"):
            return []
        names = self.vectorizer.get_feature_names_out()
        vec = profile.ravel()
        top_idx = np.argsort(-vec)
        keywords: List[str] = []
        for idx in top_idx:
            if vec[idx] <= 0.01:
                break
            token = str(names[idx])
            if len(token) > 2:
                keywords.append(token)
            if len(keywords) >= top_k:
                break
        return keywords

    def score_items_for_user(
        self,
        user_ratings: pd.DataFrame,
        favourite_cuisines: Optional[str] = None,
        favourite_dishes: Optional[str] = None,
        mood: Optional[str] = None,
        cuisine_filter: Optional[str] = None,
        dietary_preference: Optional[str] = None,
    ) -> Tuple[np.ndarray, List[str]]:
        """Return normalized taste similarity scores [0, 1] and extracted profile keywords."""
        if self.tfidf_matrix is None or self.food_df.empty:
            return np.zeros(0, dtype=np.float64), []

        profile = self.build_user_profile_vector(
            user_ratings=user_ratings,
            favourite_cuisines=favourite_cuisines,
            favourite_dishes=favourite_dishes,
            mood=mood,
            cuisine_filter=cuisine_filter,
            dietary_preference=dietary_preference,
        )
        if profile is None:
            return np.full(len(self.food_df), 0.5, dtype=np.float64), []

        keywords = self.get_top_profile_keywords(profile, top_k=8)
        raw_sims = cosine_similarity(profile, self.tfidf_matrix).ravel()
        min_s, max_s = float(np.min(raw_sims)), float(np.max(raw_sims))
        if max_s - min_s > 1e-6:
            norm_sims = (raw_sims - min_s) / (max_s - min_s)
        else:
            norm_sims = np.clip(raw_sims, 0.0, 1.0)
        return np.clip(norm_sims, 0.0, 1.0), keywords

    def predict_rating(
        self,
        user_ratings: pd.DataFrame,
        food_id: int,
        user_mean: float = 3.5,
    ) -> float:
        """Predict 1-5 rating for a dish using item-item similarity over user's rated dishes."""
        if (
            self.item_similarity_matrix is None
            or food_id not in self.food_id_to_idx
            or user_ratings.empty
        ):
            return user_mean

        target_idx = self.food_id_to_idx[food_id]
        num = 0.0
        den = 0.0
        for _, row in user_ratings.iterrows():
            fid = int(row["food_id"])
            if fid not in self.food_id_to_idx or fid == food_id:
                continue
            r_idx = self.food_id_to_idx[fid]
            sim = float(self.item_similarity_matrix[target_idx, r_idx])
            if sim > 0.05:
                num += sim * float(row["rating"])
                den += sim
        if den <= 1e-6:
            return user_mean
        return float(np.clip(num / den, 1.0, 5.0))
