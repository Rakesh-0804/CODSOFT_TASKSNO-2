"""Free AI Model Provider Orchestrator (Local Semantic AI + Ollama + Hugging Face + Groq + Gemini)."""

from __future__ import annotations

import logging
import os
from typing import Any, Dict, List, Optional

import httpx

logger = logging.getLogger(__name__)


class FreeAIProvider:
    """
    Connects FoodWise to real, free AI models in priority order:
    1. Local Ollama (http://localhost:11434) - free open-weights LLMs (llama3.2, qwen2.5, mistral, etc.)
    2. Hugging Face Inference API (HF_TOKEN) - free open-source Qwen/Llama models
    3. Groq Free Tier (GROQ_API_KEY) - Llama 3.3 70B
    4. Google Gemini Free Tier (GEMINI_API_KEY) - Gemini 2.5 Flash
    5. Always-Active Local Semantic AI (TruncatedSVD + Ridge + TF-IDF + KNN) - zero-key fallback
    """

    def __init__(self) -> None:
        self.ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")

    def detect_ollama_model(self) -> Optional[str]:
        try:
            with httpx.Client(timeout=0.8) as client:
                resp = client.get(f"{self.ollama_url}/api/tags")
                if resp.status_code == 200:
                    models = resp.json().get("models", [])
                    if models:
                        return str(models[0].get("name", ""))
        except Exception:
            pass
        return None

    def get_provider_status(self) -> Dict[str, Any]:
        """Inspect available free AI models for the UI."""
        ollama_model = self.detect_ollama_model()
        hf_ready = bool(os.getenv("HF_TOKEN"))
        groq_ready = bool(os.getenv("GROQ_API_KEY"))
        gemini_ready = bool(os.getenv("GEMINI_API_KEY"))

        providers = [
            {
                "id": "local_semantic_ai",
                "name": "Local Semantic AI (TruncatedSVD + Ridge + TF-IDF + KNN)",
                "cost": "Free (Built-in, Zero API Key)",
                "active": True,
                "model": "sklearn-svd-ridge-tfidf-knn",
            },
            {
                "id": "ollama",
                "name": "Ollama Local LLM",
                "cost": "Free (Local Open-Weights)",
                "active": bool(ollama_model),
                "model": ollama_model or "Not running on :11434",
            },
            {
                "id": "huggingface",
                "name": "Hugging Face Inference API",
                "cost": "Free Tier (HF_TOKEN)",
                "active": hf_ready,
                "model": os.getenv("HF_MODEL", "Qwen/Qwen2.5-7B-Instruct") if hf_ready else "Set HF_TOKEN to enable",
            },
            {
                "id": "groq",
                "name": "Groq Free Cloud LLM",
                "cost": "Free Tier (GROQ_API_KEY)",
                "active": groq_ready,
                "model": "llama-3.3-70b-versatile" if groq_ready else "Set GROQ_API_KEY to enable",
            },
            {
                "id": "gemini",
                "name": "Google Gemini Free Tier",
                "cost": "Free Tier (GEMINI_API_KEY)",
                "active": gemini_ready,
                "model": "gemini-2.5-flash" if gemini_ready else "Set GEMINI_API_KEY to enable",
            },
        ]

        active_primary = (
            f"Ollama ({ollama_model})"
            if ollama_model
            else ("Hugging Face (Qwen2.5-7B-Instruct)" if hf_ready else (
                "Groq (Llama-3.3-70B)" if groq_ready else (
                    "Gemini (2.5 Flash)" if gemini_ready else "Local Semantic AI (TruncatedSVD + Ridge + TF-IDF + KNN)"
                )
            ))
        )
        return {"active_primary_ai": active_primary, "providers": providers}

    def generate_customer_analysis(
        self,
        user_query: Optional[str],
        filters: Dict[str, Any],
        top_recommendations: List[Dict[str, Any]],
        possibilities: Dict[str, Any],
        profile_keywords: List[str],
        allow_external_llm: bool = True,
    ) -> Dict[str, str]:
        """
        Produce a clean customer preference & possibilities explanation using the best
        available free AI model (Ollama -> HuggingFace -> Groq -> Gemini -> Local Semantic AI).
        """
        top_names = ", ".join(
            f"{r['food_name']} (₹{r['price']} at {r['restaurant']}, {round(r['recommendation_score']*100)}% match)"
            for r in top_recommendations[:4]
        )
        combos = possibilities.get("meal_combos", [])
        combo_str = (
            f"{combos[0]['title']} (₹{combos[0]['total_price']} total)" if combos else "single-dish picks"
        )
        counts = possibilities.get("possibility_counts", {})
        prompt = (
            "You are FoodWise AI, a concise culinary recommendation analyst.\n"
            f"Customer Query: {user_query or 'Dashboard Personalized Analysis'}\n"
            f"Constraints: Diet={filters.get('dietary')}, Mood={filters.get('mood')}, "
            f"Cuisine={filters.get('cuisine')}, Budget=₹{filters.get('budget_max')}\n"
            f"Extracted Taste Keywords: {', '.join(profile_keywords[:6]) or 'general'}\n"
            f"Top Matches: {top_names}\n"
            f"Best Multi-Course Combo Within Budget: {combo_str}\n"
            f"Total Possibilities Found: {counts.get('total_single_dishes', len(top_recommendations))} dishes, "
            f"{counts.get('total_meal_combos_within_budget', 0)} combos.\n"
            "Write 2 crisp sentences explaining what you analyzed in the customer's taste/budget/location "
            "and why these recommendations and combos fit best."
        )

        if allow_external_llm:
            # 1. Try local Ollama
            ollama_model = self.detect_ollama_model()
            if ollama_model:
                try:
                    with httpx.Client(timeout=4.0) as client:
                        resp = client.post(
                            f"{self.ollama_url}/api/generate",
                            json={"model": ollama_model, "prompt": prompt, "stream": False},
                        )
                        if resp.status_code == 200 and resp.json().get("response"):
                            return {
                                "model_used": f"Ollama ({ollama_model})",
                                "narrative": resp.json()["response"].strip(),
                            }
                except Exception as exc:
                    logger.debug("Ollama call failed: %s", exc)

            # 2. Try Hugging Face Inference API
            hf_token = os.getenv("HF_TOKEN")
            if hf_token:
                hf_model = os.getenv("HF_MODEL", "Qwen/Qwen2.5-7B-Instruct")
                try:
                    with httpx.Client(timeout=5.0) as client:
                        resp = client.post(
                            "https://router.huggingface.co/v1/chat/completions",
                            headers={"Authorization": f"Bearer {hf_token}"},
                            json={
                                "model": hf_model,
                                "messages": [{"role": "user", "content": prompt}],
                                "max_tokens": 180,
                            },
                        )
                        if resp.status_code == 200:
                            text = resp.json()["choices"][0]["message"]["content"].strip()
                            if text:
                                return {"model_used": f"Hugging Face ({hf_model})", "narrative": text}
                except Exception as exc:
                    logger.debug("HF Inference failed: %s", exc)

            # 3. Try Groq Free Tier
            groq_key = os.getenv("GROQ_API_KEY")
            if groq_key:
                try:
                    with httpx.Client(timeout=5.0) as client:
                        resp = client.post(
                            "https://api.groq.com/openai/v1/chat/completions",
                            headers={"Authorization": f"Bearer {groq_key}"},
                            json={
                                "model": "llama-3.3-70b-versatile",
                                "messages": [{"role": "user", "content": prompt}],
                                "max_tokens": 180,
                            },
                        )
                        if resp.status_code == 200:
                            text = resp.json()["choices"][0]["message"]["content"].strip()
                            if text:
                                return {"model_used": "Groq (Llama-3.3-70B)", "narrative": text}
                except Exception as exc:
                    logger.debug("Groq failed: %s", exc)

            # 4. Try Google Gemini Free Tier
            gemini_key = os.getenv("GEMINI_API_KEY")
            if gemini_key:
                try:
                    with httpx.Client(timeout=5.0) as client:
                        resp = client.post(
                            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}",
                            json={"contents": [{"parts": [{"text": prompt}]}]},
                        )
                        if resp.status_code == 200:
                            cands = resp.json().get("candidates", [])
                            if cands:
                                text = cands[0]["content"]["parts"][0]["text"].strip()
                                if text:
                                    return {"model_used": "Gemini 2.5 Flash", "narrative": text}
                except Exception as exc:
                    logger.debug("Gemini failed: %s", exc)

        # 5. Built-in Local Free Semantic AI Synthesizer (always works, zero API key)
        kw_text = ", ".join(profile_keywords[:5]) if profile_keywords else "balanced regional flavours"
        top_dish = top_recommendations[0]["food_name"] if top_recommendations else "top local dishes"
        budget_val = int(filters.get("budget_max") or 200)
        narrative = (
            f"Semantic SVD + Ridge AI analyzed your taste signals ({kw_text}) against "
            f"{counts.get('total_single_dishes', len(top_recommendations))} compatible dishes and "
            f"{counts.get('total_meal_combos_within_budget', 0)} multi-course meal combinations within ₹{budget_val:,}. "
            f"Top pick '{top_dish}' and combo '{combo_str}' maximize your flavour affinity, peer consensus, and proximity."
        )
        return {
            "model_used": "Local Semantic AI (TruncatedSVD + Ridge + TF-IDF + KNN)",
            "narrative": narrative,
        }


free_ai_provider = FreeAIProvider()
