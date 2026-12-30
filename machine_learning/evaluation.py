"""Offline ML evaluation: Precision@K, Recall@K, NDCG@K, RMSE, MAE, and scenario tests."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import pandas as pd

from machine_learning.collaborative import CollaborativeRecommender
from machine_learning.content_based import ContentBasedRecommender
from machine_learning.hybrid import HybridRecommender
from machine_learning.preprocessing import (
    clean_food_and_restaurants,
    clean_ratings,
    load_csv_datasets,
    train_test_split_ratings,
)

REPORT_PATH = Path(__file__).resolve().parent / "evaluation_report.json"


def _dcg(relevances: List[int]) -> float:
    return sum(rel / math.log2(idx + 2) for idx, rel in enumerate(relevances))


def evaluate_models(k: int = 5) -> Dict[str, Any]:
    """Evaluate Content-Based, Collaborative, and Hybrid models on a chronological holdout split."""
    restaurants_raw, food_raw, users_df, ratings_raw = load_csv_datasets()
    restaurants_df, food_df = clean_food_and_restaurants(restaurants_raw, food_raw)
    ratings_df = clean_ratings(ratings_raw)

    train_ratings, test_ratings = train_test_split_ratings(ratings_df, test_ratio=0.2, min_user_ratings=5)

    cb_model = ContentBasedRecommender().fit(food_df)
    cf_model = CollaborativeRecommender(n_neighbors=12).fit(train_ratings, food_df["food_id"].tolist())
    hybrid_model = HybridRecommender().fit(restaurants_df, food_raw, train_ratings)

    users_lookup = users_df.set_index("user_id")
    all_food_ids = food_df["food_id"].tolist()

    metrics_accum: Dict[str, Dict[str, List[float]]] = {
        "content_based": {"precision": [], "recall": [], "ndcg": [], "se": [], "ae": []},
        "collaborative": {"precision": [], "recall": [], "ndcg": [], "se": [], "ae": []},
        "hybrid": {"precision": [], "recall": [], "ndcg": [], "se": [], "ae": []},
    }

    for uid, test_grp in test_ratings.groupby("user_id"):
        uid_int = int(uid)
        user_train = train_ratings[train_ratings["user_id"] == uid_int]
        user_mean = float(user_train["rating"].mean()) if not user_train.empty else 3.5

        u_row = users_lookup.loc[uid_int] if uid_int in users_lookup.index else None
        diet = str(u_row["dietary_type"]) if u_row is not None else None
        budget = float(u_row["budget"]) if u_row is not None else 250.0
        fav_cuisines = str(u_row["favourite_cuisine"]) if u_row is not None else None
        u_lat = float(u_row["latitude"]) if u_row is not None else None
        u_lng = float(u_row["longitude"]) if u_row is not None else None

        for _, t_row in test_grp.iterrows():
            fid = int(t_row["food_id"])
            actual = float(t_row["rating"])

            cb_pred = cb_model.predict_rating(user_train, fid, user_mean=user_mean)
            cf_pred = cf_model.predict_single_rating(uid_int, fid)
            hy_pred = hybrid_model.predict_pure_ml_rating(uid_int, fid, alpha=0.6)

            for name, pred in [("content_based", cb_pred), ("collaborative", cf_pred), ("hybrid", hy_pred)]:
                err = pred - actual
                metrics_accum[name]["se"].append(err ** 2)
                metrics_accum[name]["ae"].append(abs(err))

        relevant_items = set(test_grp[test_grp["rating"] >= 4]["food_id"].astype(int).tolist())
        if not relevant_items:
            continue

        train_rated = set(user_train["food_id"].astype(int).tolist())
        candidate_pool = set(test_grp["food_id"].astype(int).tolist())
        unrated_pool = [f for f in all_food_ids if f not in train_rated and f not in candidate_pool]
        candidate_pool.update(unrated_pool[:40])

        cb_all_scores, _ = cb_model.score_items_for_user(user_train, favourite_cuisines=fav_cuisines)
        cf_all_scores = cf_model.score_items_for_user(uid_int)
        hy_recs = hybrid_model.recommend(
            user_id=uid_int,
            dietary_preference=diet,
            budget_max=budget,
            favourite_cuisines=fav_cuisines,
            user_lat=u_lat,
            user_lng=u_lng,
            top_k=len(all_food_ids),
            exclude_rated=True,
        )
        hy_score_map = {r["food_id"]: r["recommendation_score"] for r in hy_recs}

        cb_ranked = sorted(
            [f for f in candidate_pool if f in cb_model.food_id_to_idx],
            key=lambda f: cb_all_scores[cb_model.food_id_to_idx[f]],
            reverse=True,
        )[:k]
        cf_ranked = sorted(
            [f for f in candidate_pool if f in cf_model.food_id_to_idx],
            key=lambda f: cf_all_scores[cf_model.food_id_to_idx[f]],
            reverse=True,
        )[:k]
        hy_ranked = sorted(
            [f for f in candidate_pool if f in hy_score_map],
            key=lambda f: hy_score_map[f],
            reverse=True,
        )[:k]

        for name, ranked_ids in [
            ("content_based", cb_ranked),
            ("collaborative", cf_ranked),
            ("hybrid", hy_ranked),
        ]:
            hits = [1 if fid in relevant_items else 0 for fid in ranked_ids]
            prec = sum(hits) / max(len(ranked_ids), 1)
            rec = sum(hits) / len(relevant_items)
            ideal_hits = [1] * min(len(relevant_items), k)
            idcg = _dcg(ideal_hits)
            ndcg = _dcg(hits) / idcg if idcg > 0 else 0.0

            metrics_accum[name]["precision"].append(prec)
            metrics_accum[name]["recall"].append(rec)
            metrics_accum[name]["ndcg"].append(ndcg)

    summary: Dict[str, Any] = {
        "k": k,
        "dataset_stats": {
            "restaurants": int(len(restaurants_df)),
            "food_items": int(len(food_df)),
            "users": int(len(users_df)),
            "total_ratings": int(len(ratings_df)),
            "train_ratings": int(len(train_ratings)),
            "test_ratings": int(len(test_ratings)),
        },
        "models": {},
    }

    for name, vals in metrics_accum.items():
        summary["models"][name] = {
            f"precision@{k}": round(float(np.mean(vals["precision"])) if vals["precision"] else 0.0, 4),
            f"recall@{k}": round(float(np.mean(vals["recall"])) if vals["recall"] else 0.0, 4),
            f"ndcg@{k}": round(float(np.mean(vals["ndcg"])) if vals["ndcg"] else 0.0, 4),
            "rmse": round(float(math.sqrt(np.mean(vals["se"]))) if vals["se"] else 0.0, 4),
            "mae": round(float(np.mean(vals["ae"])) if vals["ae"] else 0.0, 4),
        }

    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    return summary


if __name__ == "__main__":
    report = evaluate_models(k=5)
    print(json.dumps(report, indent=2))
