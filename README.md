# FoodWise – AI Food & Restaurant Recommendation System

FoodWise is a full-stack Machine Learning and Free-AI web application that deeply analyzes customer preferences, evaluates all combinatorial meal and discovery possibilities, and recommends personalized dishes and restaurants.

## Key Capabilities

- **Multi-Model Free AI Engine (`machine_learning/`)**:
  - **Content-Based Filtering**: TF-IDF + Cosine Similarity over dish names, cuisines, ingredients, and moods
  - **Collaborative Filtering**: KNN + Cosine Similarity over user-item rating matrices
  - **Latent Semantic AI (`TruncatedSVD`)**: Discovers latent culinary dimensions across 744 dishes and 100 users
  - **Affinity Predictor (`Ridge` Regression)**: Predicts customer rating affinity for unrated dishes
  - **Combinatorial Possibility Analyzer**: Generates exact matches, multi-course meal combos within budget, cross-cuisine discoveries, and value picks across all customer inputs
  - **Free LLM Orchestrator (`backend/services/ai_provider.py`)**: Supports local **Ollama** (`llama3.2` / `qwen2.5`), **Hugging Face Inference API** (`HF_TOKEN`), **Groq** (`GROQ_API_KEY`), **Gemini** (`GEMINI_API_KEY`), with an always-on local Semantic AI fallback requiring zero API keys
- **Full-Stack Web App**:
  - **Backend (`backend/`)**: FastAPI + SQLAlchemy (SQLite by default, PostgreSQL-ready via `DATABASE_URL`) + OpenStreetMap Overpass GPS surroundings discovery
  - **Frontend (`frontend/`)**: Next.js (App Router, TypeScript), Tailwind CSS, OpenStreetMap + Leaflet, budgets up to ₹20,000+, dish image assets, and the live **AI Engine Spotlight**

## Quick Start

```powershell
# 1. Install Python dependencies & train ML models
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python -m machine_learning.train

# 2. Install frontend dependencies
cd frontend
npm install
cd ..

# 3. Run both backend (port 8000) & frontend (port 3000)
npm run dev
```

Demo login: `ananya@foodwise.ai` / `foodwise123` (Kurnool · Veg · ₹200 · South Indian).
