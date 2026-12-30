export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface UserPreferences {
  preference_id: number;
  user_id: number;
  favourite_cuisine: string;
  budget_min: number;
  budget_max: number;
  dietary_preference: string;
  favourite_dishes: string;
  location_name: string;
  latitude: number;
  longitude: number;
}

export interface User {
  user_id: number;
  name: string;
  email: string;
  budget: number;
  dietary_type: string;
  location: string;
  latitude: number;
  longitude: number;
  preferences?: UserPreferences | null;
}

export interface RecommendationItem {
  food_id: number;
  food_name: string;
  restaurant_id: number;
  restaurant: string;
  restaurant_location: string;
  city: string;
  category: string;
  cuisine: string;
  price: number;
  dietary_type: string;
  ingredients: string;
  mood_tags: string;
  image_url?: string;
  average_rating: number;
  distance_km?: number | null;
  taste_score: number;
  collaborative_score: number;
  semantic_score?: number;
  budget_score: number;
  location_score: number;
  recommendation_score: number;
  reason: string;
  reasons: string[];
}

export interface FoodSummary {
  food_id: number;
  food_name: string;
  restaurant_id: number;
  restaurant: string;
  restaurant_location?: string;
  city?: string;
  category?: string;
  cuisine: string;
  price: number;
  dietary_type: string;
  ingredients?: string;
  mood_tags?: string;
  image_url?: string;
  average_rating: number;
  distance_km?: number | null;
  trending_score?: number;
  recent_activity?: number;
}

export interface AiPipelineStep {
  stage: string;
  what_ai_did: string;
  how_analyzed: string;
  output: string;
}

export interface AiAnalysis {
  summary: string;
  ai_model_used?: string;
  extracted_taste_keywords?: string[];
  total_catalog_dishes?: number;
  total_catalog_outlets?: number;
  total_matches: number;
  shown_count: number;
  unique_outlets: number;
  nearest_km: number | null;
  avg_match_percent: number;
  user_ratings_used: number;
  knn_peers_used?: number;
  surroundings_note?: string;
  top_pick?: {
    food_id: number;
    food_name: string;
    restaurant: string;
    price: number;
    distance_km: number | null;
    match_percent: number;
    reason: string;
  } | null;
  pipeline_steps?: AiPipelineStep[];
}

export interface MealComboItem {
  food_id: number;
  food_name: string;
  restaurant: string;
  price: number;
  dietary_type: string;
  image_url?: string;
}

export interface MealCombo {
  title: string;
  items: MealComboItem[];
  total_price: number;
  budget_remaining: number;
  same_outlet: boolean;
  combo_score: number;
}

export interface PossibilitiesPayload {
  meal_combos: MealCombo[];
  cross_cuisine_discoveries: RecommendationItem[];
  best_value_picks: RecommendationItem[];
  group_feast_options: RecommendationItem[];
  possibility_counts: {
    total_single_dishes: number;
    total_meal_combos_within_budget: number;
    by_cuisine: Record<string, number>;
    by_dietary: Record<string, number>;
    by_mood: Record<string, number>;
  };
}

export interface RestaurantItem {
  restaurant_id: number;
  name: string;
  location: string;
  city: string;
  latitude: number;
  longitude: number;
  cuisine: string;
  average_rating: number;
  price_range: number;
  description: string;
  distance_km?: number | null;
  dish_count: number;
  menu?: Array<{
    food_id: number;
    food_name: string;
    category: string;
    cuisine: string;
    price: number;
    dietary_type: string;
    ingredients: string;
    mood_tags: string;
    image_url?: string;
    average_rating: number;
  }>;
}

const AUTH_STORAGE_KEY = "foodwise_auth";

export function getStoredAuth(): { token: string; user: User } | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(AUTH_STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function saveAuth(token: string, user: User): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify({ token, user }));
}

export function clearAuth(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(AUTH_STORAGE_KEY);
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const stored = getStoredAuth();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string> | undefined),
  };
  if (stored?.token) {
    headers["Authorization"] = `Bearer ${stored.token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
    cache: "no-store",
  });

  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) msg = String(body.detail);
    } catch {
      // ignore json parse error
    }
    throw new Error(msg);
  }
  return res.json() as Promise<T>;
}
