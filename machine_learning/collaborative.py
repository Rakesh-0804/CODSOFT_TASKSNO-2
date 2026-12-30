"""Collaborative Filtering engine using K-Nearest Neighbors (KNN) and Cosine Similarity."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors


class CollaborativeRecommender:
    """User-based Collaborative Filtering using KNN with Cosine distance."""

    def __init__(self, n_neighbors: int = 12) -> None:
        self.n_neighbors = n_neighbors
        self.food_ids: List[int] = []
        self.user_ids: List[int] = []
        self.user_id_to_idx: Dict[int, int] = {}
        self.food_id_to_idx: Dict[int, int] = {}
        self.rating_matrix: np.ndarray = np.zeros((0, 0), dtype=np.float64)
        self.centered_matrix: np.ndarray = np.zeros((0, 0), dtype=np.float64)
        self.user_means: np.ndarray = np.zeros(0, dtype=np.float64)
        self.global_mean: float = 3.5
        self.knn: Optional[NearestNeighbors] = None

    def fit(self, ratings_df: pd.DataFrame, food_ids: List[int]) -> "CollaborativeRecommender":
        """Fit KNN model on the user-item rating matrix."""
        self.food_ids = [int(f) for f in food_ids]
        self.food_id_to_idx = {fid: idx for idx, fid in enumerate(self.food_ids)}

        if ratings_df.empty:
            self.user_ids = []
            self.user_id_to_idx = {}
            self.rating_matrix = np.zeros((0, len(self.food_ids)), dtype=np.float64)
            self.centered_matrix = self.rating_matrix.copy()
            self.user_means = np.zeros(0, dtype=np.float64)
            self.knn = None
            return self

        self.global_mean = float(ratings_df["rating"].mean())
        pivot = ratings_df.pivot_table(
            index="user_id", columns="food_id", values="rating", aggfunc="mean"
        ).reindex(columns=self.food_ids)

        self.user_ids = [int(uid) for uid in pivot.index.tolist()]
        self.user_id_to_idx = {uid: idx for idx, uid in enumerate(self.user_ids)}

        raw = pivot.to_numpy(dtype=np.float64)
        rated_mask = ~np.isnan(raw)
        self.user_means = np.where(
            rated_mask.sum(axis=1) > 0,
            np.nanmean(raw, axis=1),
            self.global_mean,
        )
        centered = np.zeros_like(raw)
        for u_idx in range(raw.shape[0]):
            mask = rated_mask[u_idx]
            centered[u_idx, mask] = raw[u_idx, mask] - self.user_means[u_idx]

        self.rating_matrix = np.nan_to_num(raw, nan=0.0)
        self.centered_matrix = centered

        k = min(self.n_neighbors + 1, max(1, len(self.user_ids)))
        self.knn = NearestNeighbors(n_neighbors=k, metric="cosine", algorithm="brute")
        self.knn.fit(self.rating_matrix)
        return self

    def get_similar_users(self, user_id: int, top_k: int = 5) -> List[Tuple[int, float]]:
        """Return [(other_user_id, similarity_score)] for the closest neighbors."""
        if self.knn is None or user_id not in self.user_id_to_idx or len(self.user_ids) <= 1:
            return []

        u_idx = self.user_id_to_idx[user_id]
        user_vec = self.rating_matrix[u_idx : u_idx + 1]
        if np.linalg.norm(user_vec) == 0:
            return []

        n_req = min(top_k + 1, len(self.user_ids))
        distances, indices = self.knn.kneighbors(user_vec, n_neighbors=n_req)
        results: List[Tuple[int, float]] = []
        for dist, nbr_idx in zip(distances[0], indices[0]):
            nbr_uid = self.user_ids[int(nbr_idx)]
            if nbr_uid == user_id:
                continue
            sim = float(np.clip(1.0 - dist, 0.0, 1.0))
            if sim > 0.01:
                results.append((nbr_uid, round(sim, 4)))
            if len(results) >= top_k:
                break
        return results

    def predict_ratings_vector(self, user_id: int) -> np.ndarray:
        """Predict 1-5 ratings for all food_ids for a given user using KNN weighted average."""
        n_items = len(self.food_ids)
        if self.knn is None or user_id not in self.user_id_to_idx:
            return np.full(n_items, self.global_mean, dtype=np.float64)

        u_idx = self.user_id_to_idx[user_id]
        user_mean = float(self.user_means[u_idx])
        neighbors = self.get_similar_users(user_id, top_k=self.n_neighbors)
        if not neighbors:
            return np.full(n_items, user_mean, dtype=np.float64)

        item_scores = np.full(n_items, user_mean, dtype=np.float64)
        nbr_indices = [self.user_id_to_idx[uid] for uid, _ in neighbors]
        nbr_sims = np.array([sim for _, sim in neighbors], dtype=np.float64)

        nbr_ratings = self.rating_matrix[nbr_indices]
        nbr_centered = self.centered_matrix[nbr_indices]
        rated_mask = nbr_ratings > 0

        for j in range(n_items):
            mask = rated_mask[:, j]
            if not np.any(mask):
                continue
            weights = nbr_sims[mask]
            denom = float(np.sum(weights))
            if denom > 1e-6:
                pred = user_mean + float(np.sum(weights * nbr_centered[mask, j])) / denom
                item_scores[j] = float(np.clip(pred, 1.0, 5.0))

        return item_scores

    def score_items_for_user(self, user_id: int) -> np.ndarray:
        """Return normalized collaborative scores [0, 1] aligned with self.food_ids."""
        preds = self.predict_ratings_vector(user_id)
        if len(preds) == 0:
            return preds
        return np.clip((preds - 1.0) / 4.0, 0.0, 1.0)

    def predict_single_rating(self, user_id: int, food_id: int) -> float:
        """Predict 1-5 rating for a single (user_id, food_id) pair."""
        if food_id not in self.food_id_to_idx:
            return self.global_mean
        preds = self.predict_ratings_vector(user_id)
        return float(preds[self.food_id_to_idx[food_id]])
