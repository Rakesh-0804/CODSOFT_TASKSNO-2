"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, Compass, Flame, Search, Sparkles, Utensils } from "lucide-react";
import { apiFetch, FoodSummary } from "@/services/api";
import { useAuth } from "@/context/AuthContext";
import { FoodCard } from "@/components/FoodCard";

const MOOD_CARDS = [
  { id: "comfort", title: "Comfort Food", sub: "Dosa, Idli, Pongal", emoji: "🥞", color: "bg-amber-50 border-amber-200" },
  { id: "spicy", title: "Spicy Mood", sub: "Biryani, Chilli Paneer", emoji: "🌶️", color: "bg-rose-50 border-rose-200" },
  { id: "healthy", title: "Healthy Mood", sub: "Salads, Millet Bowls", emoji: "🥗", color: "bg-emerald-50 border-emerald-200" },
  { id: "sweet", title: "Sweet Cravings", sub: "Gulab Jamun, Gelato", emoji: "🍮", color: "bg-pink-50 border-pink-200" },
];

export default function LandingPage() {
  const router = useRouter();
  const { user, loginDemoUser } = useAuth();
  const [query, setQuery] = useState("");
  const [trending, setTrending] = useState<FoodSummary[]>([]);
  const [searchResults, setSearchResults] = useState<FoodSummary[] | null>(null);
  const [loadingDemo, setLoadingDemo] = useState(false);

  useEffect(() => {
    apiFetch<{ items: FoodSummary[] }>("/food/trending?limit=4")
      .then((res) => setTrending(res.items))
      .catch(() => {});
  }, []);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) {
      setSearchResults(null);
      return;
    }
    try {
      const res = await apiFetch<{ items: FoodSummary[] }>(
        `/food?search=${encodeURIComponent(query.trim())}&limit=8`
      );
      setSearchResults(res.items);
    } catch {
      setSearchResults([]);
    }
  };

  const handleTryDemo = async () => {
    setLoadingDemo(true);
    try {
      await loginDemoUser();
      router.push("/dashboard");
    } finally {
      setLoadingDemo(false);
    }
  };

  return (
    <div className="space-y-12">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-stone-900 via-stone-800 to-saffron-900 text-white p-8 sm:p-12 shadow-lg">
        <div className="max-w-3xl space-y-5 relative z-10">
          <div className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3.5 py-1 text-xs font-semibold text-amber-300 border border-white/15">
            <Sparkles className="w-3.5 h-3.5" />
            Free Multi-Model AI (TF-IDF + KNN + Semantic SVD &amp; Ridge + Combinatorial Combos)
          </div>
          <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight leading-tight">
            What should I eat today? <br />
            <span className="text-amber-300">FoodWise analyzes every possibility.</span>
          </h1>
          <p className="text-stone-200 text-sm sm:text-base max-w-2xl leading-relaxed">
            Discover dishes, multi-course combos, and nearby outlets tailored to your flavour profile,
            dietary rules (Veg, Vegan, Non-Veg), budget up to ₹20,000+, and live GPS surroundings.
          </p>

          <form onSubmit={handleSearch} className="flex flex-col sm:flex-row gap-2.5 pt-1">
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-stone-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search dishes, ingredients, or restaurants (e.g., Masala Dosa, Biryani, Salad)..."
                className="w-full rounded-2xl bg-white text-stone-900 pl-10 pr-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-amber-400"
              />
            </div>
            <button
              type="submit"
              className="px-5 py-3 rounded-2xl bg-saffron-500 hover:bg-saffron-400 text-stone-950 font-bold text-sm transition"
            >
              Find Food
            </button>
          </form>

          <div className="flex flex-wrap items-center gap-3 pt-2">
            {user ? (
              <Link
                href="/dashboard"
                className="inline-flex items-center gap-2 rounded-xl bg-amber-300 text-stone-950 px-5 py-2.5 text-sm font-bold hover:bg-amber-200 transition"
              >
                Open My Dashboard <ArrowRight className="w-4 h-4" />
              </Link>
            ) : (
              <>
                <button
                  type="button"
                  onClick={handleTryDemo}
                  disabled={loadingDemo}
                  className="inline-flex items-center gap-2 rounded-xl bg-amber-300 text-stone-950 px-5 py-2.5 text-sm font-bold hover:bg-amber-200 transition"
                >
                  {loadingDemo ? "Signing in..." : "Try Kurnool Veg ₹200 Scenario"}
                  <ArrowRight className="w-4 h-4" />
                </button>
                <Link
                  href="/register"
                  className="inline-flex items-center gap-2 rounded-xl bg-white/10 hover:bg-white/20 text-white px-5 py-2.5 text-sm font-semibold border border-white/20 transition"
                >
                  Create Account
                </Link>
              </>
            )}
            <Link
              href="/restaurants"
              className="inline-flex items-center gap-2 rounded-xl bg-white/10 hover:bg-white/20 text-white px-4 py-2.5 text-sm font-medium transition"
            >
              <Compass className="w-4 h-4 text-amber-300" /> Explore Map
            </Link>
          </div>
        </div>
      </section>

      {searchResults !== null && (
        <section className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold text-stone-900">
              Search Results ({searchResults.length})
            </h2>
            <button
              type="button"
              onClick={() => {
                setQuery("");
                setSearchResults(null);
              }}
              className="text-xs font-semibold text-saffron-700 hover:underline"
            >
              Clear Search
            </button>
          </div>
          {searchResults.length === 0 ? (
            <div className="rounded-2xl border border-stone-200 bg-white p-6 text-sm text-stone-500">
              No dishes matched &ldquo;{query}&rdquo;. Try another keyword or ask the{" "}
              <Link href="/recommendations" className="text-saffron-700 font-semibold underline">
                AI Food Assistant
              </Link>
              .
            </div>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              {searchResults.map((item) => (
                <FoodCard key={item.food_id} item={item} />
              ))}
            </div>
          )}
        </section>
      )}

      <section className="space-y-4">
        <div>
          <h2 className="text-xl font-bold text-stone-900">Search by Mood</h2>
          <p className="text-xs text-stone-500">Jump straight to personalized ML picks for how you feel right now</p>
        </div>
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {MOOD_CARDS.map((m) => (
            <Link
              key={m.id}
              href={`/dashboard?mood=${m.id}`}
              className={`rounded-2xl border p-4 hover:shadow-md transition flex items-center gap-3.5 ${m.color}`}
            >
              <span className="text-3xl">{m.emoji}</span>
              <div>
                <div className="font-bold text-stone-900 text-sm">{m.title}</div>
                <div className="text-xs text-stone-600">{m.sub}</div>
              </div>
            </Link>
          ))}
        </div>
      </section>

      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Flame className="w-5 h-5 text-saffron-600" />
            <div>
              <h2 className="text-xl font-bold text-stone-900">Trending Dishes</h2>
              <p className="text-xs text-stone-500">Ranked by recent activity, views, and high community ratings</p>
            </div>
          </div>
          <Link href="/dashboard" className="text-xs font-semibold text-saffron-700 hover:underline">
            See Personalized Picks →
          </Link>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {trending.map((item) => (
            <FoodCard key={item.food_id} item={item} />
          ))}
        </div>
      </section>

      <section className="rounded-3xl border border-amber-200 bg-white p-6 sm:p-8 shadow-sm">
        <div className="flex items-center gap-2 mb-4">
          <Utensils className="w-5 h-5 text-saffron-600" />
          <h2 className="text-xl font-bold text-stone-900">How FoodWise Free AI Works</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-sm">
          <div className="rounded-2xl bg-amber-50/70 p-4 border border-amber-100 space-y-1.5">
            <div className="font-bold text-stone-900">1. Content-Based (TF-IDF)</div>
            <p className="text-xs text-stone-600 leading-relaxed">
              Extracts taste keywords from rated dishes, cuisines, and ingredients via TF-IDF + Cosine Similarity.
            </p>
          </div>
          <div className="rounded-2xl bg-orange-50/70 p-4 border border-orange-100 space-y-1.5">
            <div className="font-bold text-stone-900">2. Collaborative (KNN)</div>
            <p className="text-xs text-stone-600 leading-relaxed">
              Finds taste-twin foodies via K-Nearest Neighbors and surfaces dishes they rated highly.
            </p>
          </div>
          <div className="rounded-2xl bg-purple-50/70 p-4 border border-purple-100 space-y-1.5">
            <div className="font-bold text-stone-900">3. Semantic SVD + Ridge AI</div>
            <p className="text-xs text-stone-600 leading-relaxed">
              Projects 744 dishes into TruncatedSVD latent embeddings and trains Ridge regression per customer.
            </p>
          </div>
          <div className="rounded-2xl bg-emerald-50/70 p-4 border border-emerald-100 space-y-1.5">
            <div className="font-bold text-stone-900">4. Combinatorial + Free LLM</div>
            <p className="text-xs text-stone-600 leading-relaxed">
              Builds multi-course combos within budget &amp; synthesizes reasoning via Local Semantic AI or Ollama/HF/Groq.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
}
