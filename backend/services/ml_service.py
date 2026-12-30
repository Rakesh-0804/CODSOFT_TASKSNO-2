"""Live ML & Free AI recommendation service synchronized with the FoodWise database."""

from __future__ import annotations

import re
import threading
from typing import Any, Dict, List, Optional

import pandas as pd
from sqlalchemy.orm import Session

from backend.models.models import FoodItem, Rating, Restaurant, User, UserInteraction
from backend.services.ai_provider import free_ai_provider
from backend.services.location_service import discover_surroundings_from_osm
from machine_learning.hybrid import HybridRecommender
from machine_learning.preprocessing import haversine_km, is_dietary_allowed


class MLService:
    """Thread-safe wrapper around HybridRecommender + Semantic AI + Free LLM Provider."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.recommender = HybridRecommender()
        self.is_fitted = False

    def refresh(self, db: Session) -> None:
        restaurants = db.query(Restaurant).all()
        foods = db.query(FoodItem).all()
        ratings = db.query(Rating).all()

        if not restaurants or not foods:
            return

        rest_df = pd.DataFrame(
            [
                {
                    "restaurant_id": r.restaurant_id,
                    "name": r.name,
                    "location": r.location,
                    "city": r.city,
                    "latitude": r.latitude,
                    "longitude": r.longitude,
                    "cuisine": r.cuisine,
                    "average_rating": r.average_rating,
                    "price_range": r.price_range,
                }
                for r in restaurants
            ]
        )
        food_df = pd.DataFrame(
            [
                {
                    "food_id": f.food_id,
                    "restaurant_id": f.restaurant_id,
                    "food_name": f.food_name,
                    "category": f.category,
                    "cuisine": f.cuisine,
                    "price": f.price,
                    "dietary_type": f.dietary_type,
                    "ingredients": f.ingredients,
                    "mood_tags": f.mood_tags,
                    "image_url": f.image_url or "/images/food/dosa.svg",
                    "average_rating": f.average_rating,
                }
                for f in foods
            ]
        )
        ratings_df = pd.DataFrame(
            [
                {
                    "rating_id": rt.rating_id,
                    "user_id": rt.user_id,
                    "food_id": rt.food_id,
                    "rating": rt.rating,
                    "review": rt.review,
                    "created_at": rt.created_at.isoformat() if rt.created_at else "",
                }
                for rt in ratings
            ]
        )

        with self._lock:
            self.recommender.fit(rest_df, food_df, ratings_df)
            self.is_fitted = True

    def ensure_fitted(self, db: Session) -> None:
        if not self.is_fitted:
            self.refresh(db)

    def recommend_for_user(
        self,
        db: Session,
        user_id: int,
        mood: Optional[str] = None,
        cuisine: Optional[str] = None,
        city: Optional[str] = None,
        budget_max: Optional[float] = None,
        dietary: Optional[str] = None,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
        max_distance_km: Optional[float] = None,
        strict_budget: bool = False,
        strict_dietary_exact: bool = False,
        top_k: int = 16,
        algorithm: str = "hybrid",
        exclude_rated: bool = False,
        sort_by: str = "score",
        use_live_gps: bool = False,
        allow_external_llm: bool = False,
    ) -> Dict[str, Any]:
        """Compute recommendations, combinatorial possibilities, and AI preference analysis."""
        surroundings_note = ""
        if use_live_gps and lat is not None and lng is not None:
            added, note = discover_surroundings_from_osm(db, lat, lng, radius_km=max_distance_km or 15.0)
            surroundings_note = note
            if added > 0:
                self.refresh(db)

        self.ensure_fitted(db)

        user = db.query(User).filter(User.user_id == user_id).first()
        pref = user.preferences if user else None

        eff_dietary = dietary if dietary is not None else (
            (pref.dietary_preference if pref else None) or (user.dietary_type if user else None)
        )
        eff_budget = budget_max if budget_max is not None else (pref.budget_max if pref else (user.budget if user else 250))
        eff_cuisines = pref.favourite_cuisine if pref else "South Indian"
        eff_dishes = pref.favourite_dishes if pref else ""
        eff_lat = lat if lat is not None else (pref.latitude if pref else (user.latitude if user else 15.8281))
        eff_lng = lng if lng is not None else (pref.longitude if pref else (user.longitude if user else 78.0373))

        eff_strict_exact = strict_dietary_exact or (dietary == "Non-Veg")

        if algorithm == "content":
            weights = (1.0, 0.0, 0.0, 0.0, 0.0)
        elif algorithm == "collaborative":
            weights = (0.0, 1.0, 0.0, 0.0, 0.0)
        elif algorithm == "semantic":
            weights = (0.0, 0.0, 1.0, 0.0, 0.0)
        elif algorithm == "ml_60_40":
            weights = (0.6, 0.4, 0.0, 0.0, 0.0)
        else:
            weights = (0.35, 0.25, 0.15, 0.125, 0.125)

        with self._lock:
            orig_weights = (
                self.recommender.taste_weight,
                self.recommender.collab_weight,
                self.recommender.semantic_weight,
                self.recommender.budget_weight,
                self.recommender.location_weight,
            )
            (
                self.recommender.taste_weight,
                self.recommender.collab_weight,
                self.recommender.semantic_weight,
                self.recommender.budget_weight,
                self.recommender.location_weight,
            ) = weights
            try:
                all_matches, possibilities, profile_keywords = self.recommender.recommend_with_context(
                    user_id=user_id if user else None,
                    dietary_preference=eff_dietary,
                    strict_dietary_exact=eff_strict_exact,
                    budget_max=eff_budget,
                    favourite_cuisines=eff_cuisines,
                    favourite_dishes=eff_dishes,
                    user_lat=eff_lat,
                    user_lng=eff_lng,
                    city=city,
                    mood=mood,
                    cuisine_filter=cuisine,
                    max_distance_km=max_distance_km,
                    strict_budget=strict_budget,
                    top_k=500,
                    exclude_rated=exclude_rated,
                    sort_by=sort_by,
                )
            finally:
                (
                    self.recommender.taste_weight,
                    self.recommender.collab_weight,
                    self.recommender.semantic_weight,
                    self.recommender.budget_weight,
                    self.recommender.location_weight,
                ) = orig_weights

        recs = all_matches[:top_k]
        user_rating_count = db.query(Rating).filter(Rating.user_id == user_id).count() if user else 0
        distances = [r["distance_km"] for r in recs if r.get("distance_km") is not None]
        unique_outlets = len({r["restaurant_id"] for r in recs})

        filters_applied = {
            "dietary": eff_dietary,
            "budget_max": eff_budget,
            "mood": mood,
            "cuisine": cuisine,
            "city": city,
            "latitude": eff_lat,
            "longitude": eff_lng,
            "max_distance_km": max_distance_km,
        }

        ai_narrative = free_ai_provider.generate_customer_analysis(
            user_query=None,
            filters=filters_applied,
            top_recommendations=recs,
            possibilities=possibilities,
            profile_keywords=profile_keywords,
            allow_external_llm=allow_external_llm,
        )

        total_catalog_dishes = len(self.recommender.food_df)
        total_catalog_outlets = len(self.recommender.restaurants_df)
        knn_peers = (
            len(self.recommender.collab_model.get_similar_users(user_id, top_k=12))
            if user_id and user_id in self.recommender.collab_model.user_id_to_idx
            else 0
        )
        combo_count = possibilities.get("possibility_counts", {}).get("total_meal_combos_within_budget", 0)

        pipeline_steps = [
            {
                "stage": "1. Constraint & Dietary Guardrails",
                "what_ai_did": f"Scanned {total_catalog_dishes} dishes across {total_catalog_outlets} outlets",
                "how_analyzed": (
                    f"Hard-filtered Diet={eff_dietary or 'All'}, Mood={mood or 'All'}, "
                    f"Cuisine={cuisine or 'All'}, City={city or 'Nearby/All'}"
                    + (f", Radius<={max_distance_km}km" if max_distance_km else "")
                ),
                "output": f"{len(all_matches)} valid candidate dishes",
            },
            {
                "stage": "2. Semantic SVD + Ridge + TF-IDF Taste AI",
                "what_ai_did": "Trained TruncatedSVD + Ridge affinity predictor & TF-IDF taste vector",
                "how_analyzed": (
                    f"Extracted keywords ({', '.join(profile_keywords[:4]) or 'balanced'}) from "
                    f"{user_rating_count} ratings + saved cuisines ({eff_cuisines or 'general'})"
                ),
                "output": f"Top semantic match {round(max((r['semantic_score'] for r in recs), default=0)*100, 1)}%",
            },
            {
                "stage": "3. Collaborative KNN + Combinatorial Possibilities",
                "what_ai_did": "Evaluated peer similarity & multi-course combinations in budget",
                "how_analyzed": (
                    f"KNN matched {knn_peers} taste-twin users; explored meal combos, "
                    f"cross-cuisine bridges, and value picks <= ₹{int(eff_budget):,}"
                ),
                "output": f"{combo_count} combo possibilities within budget",
            },
            {
                "stage": "4. Final AI Ranking & Output",
                "what_ai_did": f"Synthesized insights via {ai_narrative['model_used']}",
                "how_analyzed": (
                    f"Blended Taste, KNN Peers, Semantic SVD+Ridge, Budget (₹{int(eff_budget):,}), "
                    f"and distance from ({eff_lat:.2f}, {eff_lng:.2f})"
                ),
                "output": (
                    f"Top pick: {recs[0]['food_name']} ({round(recs[0]['recommendation_score']*100, 1)}% match)"
                    if recs
                    else "No matches under current filters"
                ),
            },
        ]

        return {
            "user_id": user_id,
            "algorithm": algorithm,
            "filters_applied": filters_applied,
            "ai_analysis": {
                "summary": ai_narrative["narrative"],
                "ai_model_used": ai_narrative["model_used"],
                "extracted_taste_keywords": profile_keywords,
                "total_catalog_dishes": total_catalog_dishes,
                "total_catalog_outlets": total_catalog_outlets,
                "total_matches": len(all_matches),
                "shown_count": len(recs),
                "unique_outlets": unique_outlets,
                "nearest_km": round(min(distances), 2) if distances else None,
                "avg_match_percent": round(
                    sum(r["recommendation_score"] for r in recs) / len(recs) * 100, 1
                )
                if recs
                else 0.0,
                "user_ratings_used": user_rating_count,
                "knn_peers_used": knn_peers,
                "surroundings_note": surroundings_note,
                "top_pick": {
                    "food_id": recs[0]["food_id"],
                    "food_name": recs[0]["food_name"],
                    "restaurant": recs[0]["restaurant"],
                    "price": recs[0]["price"],
                    "distance_km": recs[0]["distance_km"],
                    "match_percent": round(recs[0]["recommendation_score"] * 100, 1),
                    "reason": recs[0]["reason"],
                }
                if recs
                else None,
                "pipeline_steps": pipeline_steps,
            },
            "possibilities": possibilities,
            "recommendations": recs,
        }

    def get_similar_foods(self, db: Session, food_id: int, top_k: int = 6) -> List[Dict[str, Any]]:
        self.ensure_fitted(db)
        with self._lock:
            return self.recommender.get_similar_foods(food_id, top_k=top_k)

    def get_similar_users(self, db: Session, user_id: int, top_k: int = 4) -> List[Dict[str, Any]]:
        self.ensure_fitted(db)
        with self._lock:
            pairs = self.recommender.collab_model.get_similar_users(user_id, top_k=top_k)

        if not pairs:
            return []

        user_rated_ids = {
            r.food_id for r in db.query(Rating).filter(Rating.user_id == user_id).all()
        }
        results: List[Dict[str, Any]] = []
        for other_uid, sim in pairs:
            other_user = db.query(User).filter(User.user_id == other_uid).first()
            if not other_user:
                continue
            top_ratings = (
                db.query(Rating, FoodItem)
                .join(FoodItem, Rating.food_id == FoodItem.food_id)
                .filter(Rating.user_id == other_uid, Rating.rating >= 4)
                .order_by(Rating.rating.desc())
                .limit(6)
                .all()
            )
            suggested_dishes = [
                {
                    "food_id": f.food_id,
                    "food_name": f.food_name,
                    "cuisine": f.cuisine,
                    "price": f.price,
                    "rating": r.rating,
                    "is_new_for_user": f.food_id not in user_rated_ids,
                }
                for r, f in top_ratings
            ][:3]
            results.append(
                {
                    "user_id": other_uid,
                    "name": other_user.name,
                    "location": other_user.location,
                    "dietary_type": other_user.dietary_type,
                    "similarity": round(sim * 100, 1),
                    "top_dishes": suggested_dishes,
                }
            )
        return results

    def get_trending_foods(
        self,
        db: Session,
        city: Optional[str] = None,
        dietary: Optional[str] = None,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
        limit: int = 8,
    ) -> List[Dict[str, Any]]:
        foods = db.query(FoodItem, Restaurant).join(Restaurant, FoodItem.restaurant_id == Restaurant.restaurant_id).all()
        interactions = db.query(UserInteraction).all()
        ratings = db.query(Rating).all()

        interaction_counts: Dict[int, float] = {}
        weight_map = {"view": 1.0, "click": 2.0, "favorite": 3.0}
        for inter in interactions:
            interaction_counts[inter.food_id] = interaction_counts.get(inter.food_id, 0.0) + weight_map.get(
                inter.interaction_type, 1.0
            )

        rating_counts: Dict[int, int] = {}
        for rt in ratings:
            if rt.rating >= 4:
                rating_counts[rt.food_id] = rating_counts.get(rt.food_id, 0) + 1

        ranked: List[Dict[str, Any]] = []
        for food, rest in foods:
            if not is_dietary_allowed(dietary, food.dietary_type, exact=(dietary == "Non-Veg")):
                continue
            if city and city.lower() != "all" and city.lower() not in rest.city.lower():
                continue

            dist = haversine_km(lat, lng, rest.latitude, rest.longitude) if (lat is not None and lng is not None) else None
            pop_score = (
                food.average_rating * 10.0
                + rating_counts.get(food.food_id, 0) * 1.8
                + interaction_counts.get(food.food_id, 0.0) * 2.5
            )
            ranked.append(
                {
                    "food_id": food.food_id,
                    "food_name": food.food_name,
                    "restaurant_id": rest.restaurant_id,
                    "restaurant": rest.name,
                    "restaurant_location": rest.location,
                    "city": rest.city,
                    "category": food.category,
                    "cuisine": food.cuisine,
                    "price": food.price,
                    "dietary_type": food.dietary_type,
                    "ingredients": food.ingredients,
                    "mood_tags": food.mood_tags,
                    "image_url": food.image_url or "/images/food/dosa.svg",
                    "average_rating": food.average_rating,
                    "distance_km": dist,
                    "trending_score": round(pop_score, 2),
                    "recent_activity": int(rating_counts.get(food.food_id, 0) + interaction_counts.get(food.food_id, 0)),
                }
            )

        ranked.sort(key=lambda x: x["trending_score"], reverse=True)
        return ranked[:limit]

    def answer_assistant_query(
        self,
        db: Session,
        query: str,
        user_id: Optional[int] = None,
        lat: Optional[float] = None,
        lng: Optional[float] = None,
        use_llm: bool = True,
    ) -> Dict[str, Any]:
        """Parse natural-language food queries and invoke free AI analysis + combinatorial possibilities."""
        q = query.lower()

        dietary = None
        if "vegan" in q:
            dietary = "Vegan"
        elif "non-veg" in q or "non veg" in q or "nonveg" in q or "chicken" in q or "mutton" in q or "fish" in q or "egg" in q:
            dietary = "Non-Veg"
        elif "veg" in q:
            dietary = "Veg"

        budget_max = None
        budget_match = re.search(r"(?:under|below|less than|within|max|rs\.?|₹)\s*([\d,]+)\s*(k)?", q)
        if budget_match:
            val = float(budget_match.group(1).replace(",", ""))
            if budget_match.group(2):
                val *= 1000
            budget_max = val
        else:
            num_match = re.search(r"₹\s*([\d,]+)\s*(k)?", q)
            if num_match:
                val = float(num_match.group(1).replace(",", ""))
                if num_match.group(2):
                    val *= 1000
                budget_max = val

        mood = None
        for m in ["comfort", "spicy", "healthy", "sweet"]:
            if m in q:
                mood = m
                break
        if not mood:
            if any(w in q for w in ["dessert", "sugar", "cake", "ice cream", "gulab"]):
                mood = "sweet"
            elif any(w in q for w in ["salad", "diet", "light", "protein", "fit"]):
                mood = "healthy"
            elif any(w in q for w in ["hot", "fiery", "chilli", "biryani"]):
                mood = "spicy"

        cuisine = None
        for c in [
            "South Indian", "North Indian", "Italian", "Chinese",
            "Fast Food", "Healthy & Salads", "Desserts & Sweets",
        ]:
            if c.lower() in q:
                cuisine = c
                break

        city = None
        for c_name in ["Kurnool", "Hyderabad", "Vijayawada", "Tirupati", "Bengaluru"]:
            if c_name.lower() in q:
                city = c_name
                break

        eff_lat = lat
        eff_lng = lng
        if user_id:
            u = db.query(User).filter(User.user_id == user_id).first()
            if u and eff_lat is None:
                eff_lat, eff_lng = u.latitude, u.longitude
                if not dietary:
                    dietary = u.dietary_type

        if eff_lat is None:
            eff_lat, eff_lng = 15.8281, 78.0373

        is_feast_query = any(w in q for w in ["feast", "group", "party", "catering", "banquet", "family", "platter"])

        rec_payload = self.recommend_for_user(
            db=db,
            user_id=user_id or 1,
            mood=mood,
            cuisine=cuisine,
            city=city,
            budget_max=budget_max,
            dietary=dietary,
            lat=eff_lat,
            lng=eff_lng,
            strict_budget=budget_max is not None,
            strict_dietary_exact=(dietary == "Non-Veg"),
            top_k=60,
            exclude_rated=False,
            sort_by="score",
            use_live_gps=("near" in q or "around" in q or "surrounding" in q),
            allow_external_llm=use_llm,
        )

        keywords = [
            w
            for w in re.findall(r"[a-z]+", q)
            if len(w) > 3 and w not in {"food", "near", "under", "suggest", "want", "looking", "best", "good", "vegetarian", "vegan"}
        ]
        recs = rec_payload["recommendations"]
        if is_feast_query:
            feast_pool = (rec_payload.get("possibilities") or {}).get("group_feast_options", [])
            feast_ids = {f["food_id"] for f in feast_pool}
            for item in recs:
                if item["food_id"] in feast_ids or item["category"] in {"Party Pack", "Catering"}:
                    item["recommendation_score"] = round(min(1.0, item["recommendation_score"] + 0.35), 4)
                    item["reason"] = "Matches your group feast / party catering request"
            # Ensure feast_pool items are included if outside top 60
            existing_ids = {r["food_id"] for r in recs}
            for f_item in feast_pool:
                if f_item["food_id"] not in existing_ids:
                    boosted = dict(f_item)
                    boosted["recommendation_score"] = round(min(1.0, boosted["recommendation_score"] + 0.35), 4)
                    boosted["reason"] = "Matches your group feast / party catering request"
                    recs.append(boosted)
        if keywords:
            for item in recs:
                haystack = f"{item['food_name']} {item['ingredients']} {item['cuisine']} {item['category']}".lower()
                if any(kw in haystack for kw in keywords):
                    item["recommendation_score"] = round(min(1.0, item["recommendation_score"] + 0.08), 4)
        recs.sort(key=lambda x: x["recommendation_score"], reverse=True)
        recs = recs[:12]

        # Generate AI narrative specifically framed around the user's question
        ai_narr = free_ai_provider.generate_customer_analysis(
            user_query=query,
            filters=rec_payload["filters_applied"],
            top_recommendations=recs,
            possibilities=rec_payload.get("possibilities") or {},
            profile_keywords=rec_payload.get("ai_analysis", {}).get("extracted_taste_keywords", []),
            allow_external_llm=use_llm,
        )
        if rec_payload.get("ai_analysis"):
            rec_payload["ai_analysis"]["summary"] = ai_narr["narrative"]
            rec_payload["ai_analysis"]["ai_model_used"] = ai_narr["model_used"]

        return {
            "query": query,
            "interpreted_filters": {
                "dietary": dietary,
                "budget_max": budget_max,
                "mood": mood,
                "cuisine": cuisine,
                "city": city,
            },
            "assistant_message": ai_narr["narrative"],
            "ai_model_used": ai_narr["model_used"],
            "ai_analysis": rec_payload.get("ai_analysis"),
            "possibilities": rec_payload.get("possibilities"),
            "recommendations": recs,
        }


ml_service = MLService()
