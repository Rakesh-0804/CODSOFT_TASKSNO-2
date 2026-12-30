"use client";

import React, { Suspense, useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Clock, Flame, LocateFixed, RefreshCw, Sparkles, Users } from "lucide-react";
import { AiAnalysis, apiFetch, FoodSummary, PossibilitiesPayload, RecommendationItem } from "@/services/api";
import { useAuth } from "@/context/AuthContext";
import { AIAnalysisSpotlight } from "@/components/AIAnalysisSpotlight";
import { Filters, FilterState } from "@/components/Filters";
import { FoodCard } from "@/components/FoodCard";
import { PossibilitiesExplorer } from "@/components/PossibilitiesExplorer";

interface SimilarUserItem {
  user_id: number;
  name: string;
  location: string;
  dietary_type: string;
  similarity: number;
  top_dishes: Array<{
    food_id: number;
    food_name: string;
    cuisine: string;
    price: number;
    rating: number;
    is_new_for_user: boolean;
  }>;
}

function DashboardContent() {
  const searchParams = useSearchParams();
  const initialMood = searchParams.get("mood") || "all";
  const { user, loginDemoUser } = useAuth();
  const activeUserId = user?.user_id || 1;

  const [filters, setFilters] = useState<FilterState>({
    mood: initialMood,
    cuisine: "all",
    dietary: user?.dietary_type || "all",
    budgetMax: user?.budget || 250,
    city: user?.location || "Kurnool",
    maxDistanceKm: null,
    sortBy: "score",
  });

  const [topK, setTopK] = useState(16);
  const [gpsCoords, setGpsCoords] = useState<{ lat: number; lng: number } | null>(null);
  const [gpsLabel, setGpsLabel] = useState("");
  const [recs, setRecs] = useState<RecommendationItem[]>([]);
  const [aiAnalysis, setAiAnalysis] = useState<AiAnalysis | null>(null);
  const [possibilities, setPossibilities] = useState<PossibilitiesPayload | null>(null);
  const [trending, setTrending] = useState<FoodSummary[]>([]);
  const [recent, setRecent] = useState<FoodSummary[]>([]);
  const [similarUsers, setSimilarUsers] = useState<SimilarUserItem[]>([]);
  const [favFoodIds, setFavFoodIds] = useState<Set<number>>(new Set());
  const [toast, setToast] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user) {
      setFilters((prev) => ({
        ...prev,
        dietary: user.preferences?.dietary_preference || user.dietary_type || "Veg",
        budgetMax: user.preferences?.budget_max || user.budget || 250,
        city: gpsCoords ? "all" : user.location || "Kurnool",
      }));
    }
  }, [user, gpsCoords]);

  const handleUseCurrentLocation = () => {
    if (!navigator.geolocation) {
      setToast("Browser geolocation is not supported here.");
      return;
    }
    setToast("Detecting your current location and discovering surrounding outlets...");
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        const lat = Number(pos.coords.latitude.toFixed(6));
        const lng = Number(pos.coords.longitude.toFixed(6));
        setGpsCoords({ lat, lng });
        setGpsLabel(`${lat.toFixed(2)}, ${lng.toFixed(2)}`);
        setFilters((prev) => ({
          ...prev,
          city: "all",
          maxDistanceKm: 15,
          sortBy: "distance",
        }));
        setToast(`Using your current GPS location (${lat.toFixed(3)}, ${lng.toFixed(3)})`);
        setTimeout(() => setToast(""), 3500);
      },
      () => {
        setToast("Location permission was denied. Showing Kurnool default location.");
        setTimeout(() => setToast(""), 3500);
      }
    );
  };

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    try {
      const activeLat = gpsCoords?.lat ?? user?.latitude ?? 15.8281;
      const activeLng = gpsCoords?.lng ?? user?.longitude ?? 78.0373;

      const params = new URLSearchParams({
        top_k: String(topK),
        mood: filters.mood,
        cuisine: filters.cuisine,
        dietary: filters.dietary,
        budget_max: String(filters.budgetMax),
        city: filters.city,
        latitude: String(activeLat),
        longitude: String(activeLng),
        sort_by: filters.sortBy,
        use_live_gps: String(Boolean(gpsCoords)),
      });
      if (filters.maxDistanceKm !== null) {
        params.set("max_distance_km", String(filters.maxDistanceKm));
      }

      const [recRes, trendRes, recentRes, simRes, favRes] = await Promise.all([
        apiFetch<{
          recommendations: RecommendationItem[];
          ai_analysis?: AiAnalysis;
          possibilities?: PossibilitiesPayload;
        }>(`/recommendations/${activeUserId}?${params.toString()}`),
        apiFetch<{ items: FoodSummary[] }>(
          `/food/trending?city=${encodeURIComponent(filters.city)}&dietary=${encodeURIComponent(
            filters.dietary
          )}&latitude=${activeLat}&longitude=${activeLng}&limit=8`
        ),
        apiFetch<{ items: FoodSummary[] }>(`/interactions/recent/${activeUserId}?limit=4`),
        apiFetch<{ similar_users: SimilarUserItem[] }>(
          `/recommendations/similar-users/${activeUserId}?top_k=3`
        ),
        apiFetch<{ favorites: Array<{ food_id: number | null }> }>(
          `/favorites?user_id=${activeUserId}`
        ),
      ]);

      setRecs(recRes.recommendations);
      setAiAnalysis(recRes.ai_analysis || null);
      setPossibilities(recRes.possibilities || null);
      setTrending(trendRes.items);
      setRecent(recentRes.items);
      setSimilarUsers(simRes.similar_users);
      setFavFoodIds(
        new Set(
          favRes.favorites
            .map((f) => f.food_id)
            .filter((id): id is number => typeof id === "number")
        )
      );
    } finally {
      setLoading(false);
    }
  }, [activeUserId, filters, user, gpsCoords, topK]);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const handleRate = async (foodId: number, rating: number) => {
    await apiFetch(`/ratings?user_id=${activeUserId}`, {
      method: "POST",
      body: JSON.stringify({ food_id: foodId, rating, review: "Rated from dashboard" }),
    });
    setToast(`Saved ${rating}/5 rating — Free AI models retrained & recommendations updated!`);
    await loadDashboard();
    setTimeout(() => setToast(""), 3500);
  };

  const handleFavorite = async (foodId: number, restaurantId: number) => {
    await apiFetch(`/favorites?user_id=${activeUserId}`, {
      method: "POST",
      body: JSON.stringify({ food_id: foodId, restaurant_id: restaurantId }),
    });
    setFavFoodIds((prev) => new Set(prev).add(foodId));
    setToast("Saved to your favorites!");
    setTimeout(() => setToast(""), 2500);
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-stone-900 flex items-center gap-2">
            <Sparkles className="w-6 h-6 text-saffron-600" />
            {user ? `${user.name.split(" ")[0]}'s FoodWise AI Dashboard` : "FoodWise AI Recommendation Dashboard"}
          </h1>
          <p className="text-xs text-stone-500 mt-1">
            {gpsCoords
              ? `Live GPS Surroundings (${gpsCoords.lat.toFixed(3)}, ${gpsCoords.lng.toFixed(3)})`
              : `${user ? user.location : "Kurnool"}`} · Diet: {filters.dietary} · Budget ₹{filters.budgetMax.toLocaleString("en-IN")}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={handleUseCurrentLocation}
            className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold transition ${
              gpsCoords
                ? "bg-blue-600 text-white"
                : "bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100"
            }`}
          >
            <LocateFixed className="w-3.5 h-3.5" />
            {gpsCoords ? "GPS Active (Refresh)" : "Use Current Location"}
          </button>
          {!user && (
            <button
              type="button"
              onClick={() => loginDemoUser()}
              className="px-3.5 py-2 rounded-xl bg-amber-100 text-saffron-900 text-xs font-bold hover:bg-amber-200 transition"
            >
              Sign in as Demo User
            </button>
          )}
          <Link
            href="/preferences"
            className="px-3.5 py-2 rounded-xl border border-stone-200 bg-white text-xs font-semibold text-stone-700 hover:bg-stone-50"
          >
            Edit Preferences
          </Link>
          <button
            type="button"
            onClick={loadDashboard}
            className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-saffron-600 text-white text-xs font-bold hover:bg-saffron-700 transition"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} /> Refresh
          </button>
        </div>
      </div>

      {toast && (
        <div className="rounded-2xl bg-emerald-50 border border-emerald-200 px-4 py-2.5 text-xs font-semibold text-emerald-800">
          {toast}
        </div>
      )}

      <Filters
        filters={filters}
        onChange={setFilters}
        onUseGps={handleUseCurrentLocation}
        gpsActive={Boolean(gpsCoords)}
        gpsLabel={gpsLabel}
      />

      <AIAnalysisSpotlight analysis={aiAnalysis} />

      <PossibilitiesExplorer possibilities={possibilities} />

      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-xl font-bold text-stone-900">
              Recommended for You ({recs.length}
              {aiAnalysis && aiAnalysis.total_matches > recs.length ? ` of ${aiAnalysis.total_matches}` : ""})
            </h2>
            <p className="text-xs text-stone-500">
              Ranked by Hybrid Free AI (TF-IDF + KNN Peers + Semantic SVD/Ridge + Budget + Distance).
            </p>
          </div>
          <Link href="/recommendations" className="text-xs font-semibold text-saffron-700 hover:underline">
            AI Lab &amp; Free LLM Providers →
          </Link>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {[1, 2, 3, 4, 5, 6, 7, 8].map((n) => (
              <div key={n} className="h-72 rounded-2xl bg-stone-200/60 animate-pulse" />
            ))}
          </div>
        ) : recs.length === 0 ? (
          <div className="rounded-2xl border border-stone-200 bg-white p-8 text-center space-y-3">
            <p className="text-sm text-stone-600">
              No dishes matched all active constraints simultaneously.
            </p>
            <button
              type="button"
              onClick={() =>
                setFilters({
                  mood: "all",
                  cuisine: "all",
                  dietary: "all",
                  budgetMax: 500,
                  city: "all",
                  maxDistanceKm: null,
                  sortBy: "score",
                })
              }
              className="px-4 py-2 rounded-xl bg-saffron-600 text-white text-xs font-bold"
            >
              Reset Filters
            </button>
          </div>
        ) : (
          <>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {recs.map((item) => (
                <FoodCard
                  key={item.food_id}
                  item={item}
                  onRate={handleRate}
                  onFavorite={handleFavorite}
                  isFavorited={favFoodIds.has(item.food_id)}
                />
              ))}
            </div>
            {aiAnalysis && aiAnalysis.total_matches > recs.length && topK < 48 && (
              <div className="text-center pt-2">
                <button
                  type="button"
                  onClick={() => setTopK((prev) => prev + 16)}
                  className="px-6 py-2.5 rounded-xl border border-saffron-300 bg-saffron-50 text-saffron-900 text-xs font-bold hover:bg-saffron-100 transition"
                >
                  Load More Suggestions ({aiAnalysis.total_matches - recs.length} more available)
                </button>
              </div>
            )}
          </>
        )}
      </section>

      {similarUsers.length > 0 && (
        <section className="space-y-4">
          <div className="flex items-center gap-2">
            <Users className="w-5 h-5 text-saffron-600" />
            <div>
              <h2 className="text-xl font-bold text-stone-900">Similar-Taste Foodies</h2>
              <p className="text-xs text-stone-500">
                Discovered via KNN Collaborative Filtering over cosine user similarity
              </p>
            </div>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {similarUsers.map((su) => (
              <div key={su.user_id} className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm space-y-3">
                <div className="flex items-center justify-between">
                  <div>
                    <div className="font-bold text-stone-900 text-sm">{su.name}</div>
                    <div className="text-xs text-stone-500">
                      {su.location} · {su.dietary_type}
                    </div>
                  </div>
                  <span className="rounded-full bg-saffron-50 border border-saffron-200 px-2.5 py-0.5 text-xs font-bold text-saffron-800">
                    {su.similarity}% Match
                  </span>
                </div>
                <div className="space-y-1.5">
                  {su.top_dishes.map((d) => (
                    <Link
                      key={d.food_id}
                      href={`/food/${d.food_id}`}
                      className="flex items-center justify-between text-xs rounded-xl bg-stone-50 hover:bg-amber-50 px-3 py-2 transition"
                    >
                      <span className="font-medium text-stone-800 truncate pr-2">
                        {d.food_name}{" "}
                        {d.is_new_for_user && (
                          <span className="ml-1 text-[10px] font-bold text-emerald-700">NEW</span>
                        )}
                      </span>
                      <span className="text-stone-600 shrink-0">
                        ★ {d.rating} · ₹{d.price}
                      </span>
                    </Link>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </section>
      )}

      <section className="space-y-4">
        <div className="flex items-center gap-2">
          <Flame className="w-5 h-5 text-saffron-600" />
          <div>
            <h2 className="text-xl font-bold text-stone-900">Popular Near You</h2>
            <p className="text-xs text-stone-500">Top trending dishes matching your dietary filter</p>
          </div>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {trending.map((item) => (
            <FoodCard
              key={item.food_id}
              item={item}
              onRate={handleRate}
              onFavorite={handleFavorite}
              isFavorited={favFoodIds.has(item.food_id)}
            />
          ))}
        </div>
      </section>

      {recent.length > 0 && (
        <section className="space-y-4">
          <div className="flex items-center gap-2">
            <Clock className="w-5 h-5 text-saffron-600" />
            <h2 className="text-xl font-bold text-stone-900">Recently Viewed Dishes</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {recent.map((item) => (
              <FoodCard key={item.food_id} item={item} />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

export default function DashboardPage() {
  return (
    <Suspense fallback={<div className="p-8 text-sm text-stone-500">Loading FoodWise AI dashboard...</div>}>
      <DashboardContent />
    </Suspense>
  );
}
