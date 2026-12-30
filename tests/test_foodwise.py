"""End-to-end tests for FoodWise ML Engine, Semantic AI, Combinatorial Possibilities, and FastAPI Backend."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import app
from machine_learning.hybrid import HybridRecommender
from machine_learning.preprocessing import load_csv_datasets


def test_ml_semantic_and_combinatorial_possibilities():
    rest_df, food_df, _, ratings_df = load_csv_datasets()
    model = HybridRecommender().fit(rest_df, food_df, ratings_df)

    # Cold-start Vegan user
    vegan_recs, vegan_poss, _ = model.recommend_with_context(
        user_id=None,
        dietary_preference="Vegan",
        budget_max=200,
        favourite_cuisines="South Indian",
        user_lat=15.8281,
        user_lng=78.0373,
        top_k=10,
    )
    assert len(vegan_recs) > 0
    assert all(r["dietary_type"] == "Vegan" for r in vegan_recs)
    assert vegan_poss["possibility_counts"]["total_single_dishes"] >= 10
    assert len(vegan_poss["meal_combos"]) >= 1
    assert all(c["total_price"] <= 200 for c in vegan_poss["meal_combos"])

    # Veg user in Kurnool (Demo user 1)
    veg_recs, _, keywords = model.recommend_with_context(
        user_id=1,
        dietary_preference="Veg",
        budget_max=200,
        favourite_cuisines="South Indian",
        user_lat=15.8281,
        user_lng=78.0373,
        top_k=10,
    )
    assert len(veg_recs) == 10
    assert all(r["dietary_type"] in {"Veg", "Vegan"} for r in veg_recs)
    assert len(keywords) >= 1

    # Similar users check
    sim_users = model.collab_model.get_similar_users(1, top_k=5)
    assert len(sim_users) >= 1


def test_api_end_to_end():
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["ml_ready"] is True

        # Free AI providers status endpoint
        providers = client.get("/recommendations/ai/providers")
        assert providers.status_code == 200
        assert "Local Semantic AI" in providers.json()["active_primary_ai"]

        # Register new user
        reg = client.post(
            "/auth/register",
            json={
                "name": "Test Foodie",
                "email": "testfoodie_pytest@example.com",
                "password": "password123",
                "budget": 1000,
                "dietary_type": "Veg",
                "favourite_cuisine": "South Indian",
                "location": "Kurnool",
                "latitude": 15.8281,
                "longitude": 78.0373,
            },
        )
        if reg.status_code == 400:
            reg = client.post(
                "/auth/login",
                json={"email": "testfoodie_pytest@example.com", "password": "password123"},
            )
        assert reg.status_code in (200, 201)
        token = reg.json()["access_token"]
        uid = reg.json()["user"]["user_id"]
        headers = {"Authorization": f"Bearer {token}"}

        # Nearby restaurants in Kurnool
        nearby = client.get("/restaurants/nearby?latitude=15.8281&longitude=78.0373&radius_km=10")
        assert nearby.status_code == 200
        assert nearby.json()["count"] >= 1

        # Personalized recommendations + AI Analysis + Combinatorial Possibilities
        recs = client.get(f"/recommendations/{uid}?top_k=16", headers=headers)
        assert recs.status_code == 200
        rec_items = recs.json()["recommendations"]
        assert len(rec_items) >= 10
        assert all(item["dietary_type"] in {"Veg", "Vegan"} for item in rec_items)
        assert all(item.get("image_url", "").startswith("/images/food/") for item in rec_items)
        ai_analysis = recs.json()["ai_analysis"]
        assert ai_analysis["total_matches"] >= 10
        assert len(ai_analysis["pipeline_steps"]) == 4
        assert ai_analysis["top_pick"]["food_name"]
        assert ai_analysis["ai_model_used"]
        assert recs.json()["possibilities"]["possibility_counts"]["total_meal_combos_within_budget"] >= 1

        # Explicit Spicy + Non-Veg filter
        nonveg_spicy = client.get(
            f"/recommendations/{uid}?dietary=Non-Veg&mood=spicy&city=Kurnool&top_k=16",
            headers=headers,
        )
        assert nonveg_spicy.status_code == 200
        nv_items = nonveg_spicy.json()["recommendations"]
        assert len(nv_items) >= 8
        assert all(item["dietary_type"] == "Non-Veg" for item in nv_items)
        assert all("spicy" in item["mood_tags"].lower() for item in nv_items)

        # Comfort + Non-Veg filter
        nonveg_comfort = client.get(
            f"/recommendations/{uid}?dietary=Non-Veg&mood=comfort&city=Kurnool&top_k=16",
            headers=headers,
        )
        assert nonveg_comfort.status_code == 200
        assert len(nonveg_comfort.json()["recommendations"]) >= 8

        # High budget support up to ₹20,000 + group feast possibilities
        high_budget = client.get(
            f"/recommendations/{uid}?dietary=all&budget_max=20000&city=all&top_k=16",
            headers=headers,
        )
        assert high_budget.status_code == 200
        assert len(high_budget.json()["recommendations"]) == 16
        assert len(high_budget.json()["possibilities"]["group_feast_options"]) >= 1

        # Semantic SVD+Ridge algorithm mode
        semantic = client.get(f"/recommendations/{uid}?algorithm=semantic&top_k=5", headers=headers)
        assert semantic.status_code == 200
        assert len(semantic.json()["recommendations"]) == 5

        # AI Food Assistant
        assist = client.post(
            "/recommendations/assistant",
            json={"query": "Suggest vegetarian food under ₹150 near me", "user_id": uid, "use_llm": False},
        )
        assert assist.status_code == 200
        assert all(item["price"] <= 150 for item in assist.json()["recommendations"])
        assert assist.json()["ai_model_used"]

        # Submit rating & trigger live ML refresh
        target_food_id = rec_items[0]["food_id"]
        rate = client.post(
            "/ratings",
            json={"food_id": target_food_id, "rating": 5, "review": "Loved it!"},
            headers=headers,
        )
        assert rate.status_code == 200

        # Favorites add, get, delete
        fav_add = client.post("/favorites", json={"food_id": target_food_id}, headers=headers)
        assert fav_add.status_code == 200
        fav_id = fav_add.json()["favorite_id"]
        fav_list = client.get("/favorites", headers=headers)
        assert fav_list.status_code == 200
        assert any(f["favorite_id"] == fav_id for f in fav_list.json()["favorites"])
        fav_del = client.delete(f"/favorites/{fav_id}", headers=headers)
        assert fav_del.status_code == 200

        # Similar foods, price comparison, evaluation metrics
        sim = client.get(f"/recommendations/similar?food_id={target_food_id}&top_k=4")
        assert sim.status_code == 200
        assert len(sim.json()["similar_foods"]) >= 1

        comp = client.get(f"/food/{target_food_id}/price-comparison")
        assert comp.status_code == 200

        eval_res = client.get("/recommendations/metrics/evaluation")
        assert eval_res.status_code == 200
        assert "hybrid" in eval_res.json()["models"]
