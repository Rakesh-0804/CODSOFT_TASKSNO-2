"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, Heart, MapPin, Sparkles, Star, Tag } from "lucide-react";
import { apiFetch } from "@/services/api";
import { useAuth } from "@/context/AuthContext";
import { Rating } from "@/components/Rating";

interface FoodDetail {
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
  restaurant: {
    restaurant_id: number;
    name: string;
    location: string;
    city: string;
    average_rating: number;
  };
  reviews: Array<{
    rating_id: number;
    user_name: string;
    rating: number;
    review: string;
    created_at: string;
  }>;
  similar_foods: Array<{
    food_id: number;
    food_name: string;
    restaurant: string;
    cuisine: string;
    price: number;
    dietary_type: string;
    image_url?: string;
    average_rating: number;
    similarity_score: number;
  }>;
}

interface PriceOption {
  food_id: number;
  food_name: string;
  restaurant: string;
  location: string;
  price: number;
  average_rating: number;
  is_current: boolean;
}

export default function FoodDetailPage() {
  const params = useParams<{ id: string }>();
  const foodId = Number(params.id);
  const { user } = useAuth();
  const activeUserId = user?.user_id || 1;

  const [detail, setDetail] = useState<FoodDetail | null>(null);
  const [priceOptions, setPriceOptions] = useState<PriceOption[]>([]);
  const [ratingScore, setRatingScore] = useState(5);
  const [reviewText, setReviewText] = useState("");
  const [feedbackMsg, setFeedbackMsg] = useState("");

  const loadDetail = useCallback(async () => {
    if (!foodId) return;
    const [d, p] = await Promise.all([
      apiFetch<FoodDetail>(`/food/${foodId}`),
      apiFetch<{ options: PriceOption[] }>(`/food/${foodId}/price-comparison`),
    ]);
    setDetail(d);
    setPriceOptions(p.options);
  }, [foodId]);

  useEffect(() => {
    loadDetail();
    if (foodId) {
      apiFetch(`/interactions?user_id=${activeUserId}`, {
        method: "POST",
        body: JSON.stringify({ food_id: foodId, interaction_type: "view" }),
      }).catch(() => {});
    }
  }, [foodId, activeUserId, loadDetail]);

  const handleSubmitReview = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch(`/ratings?user_id=${activeUserId}`, {
      method: "POST",
      body: JSON.stringify({
        food_id: foodId,
        rating: ratingScore,
        review: reviewText,
      }),
    });
    setReviewText("");
    setFeedbackMsg("Rating submitted! Your AI preference profile and recommendations have been updated.");
    await loadDetail();
  };

  const handleSaveFavorite = async () => {
    if (!detail) return;
    await apiFetch(`/favorites?user_id=${activeUserId}`, {
      method: "POST",
      body: JSON.stringify({
        food_id: detail.food_id,
        restaurant_id: detail.restaurant.restaurant_id,
      }),
    });
    setFeedbackMsg("Added to your favorites!");
  };

  if (!detail) {
    return <div className="p-8 text-sm text-stone-500">Loading dish details...</div>;
  }

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      <Link href="/dashboard" className="inline-flex items-center gap-1.5 text-xs font-semibold text-stone-600 hover:text-saffron-700">
        <ArrowLeft className="w-4 h-4" /> Back to Dashboard
      </Link>

      <div className="rounded-3xl border border-amber-200 bg-white overflow-hidden shadow-sm">
        <div className="h-56 sm:h-64 w-full bg-amber-50 overflow-hidden relative">
          <img
            src={detail.image_url || "/images/food/dosa.svg"}
            alt={detail.food_name}
            className="w-full h-full object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/55 via-transparent to-transparent" />
          <div className="absolute bottom-4 left-6 right-6 flex items-end justify-between text-white">
            <h1 className="text-2xl sm:text-4xl font-extrabold drop-shadow">{detail.food_name}</h1>
            <div className="text-2xl sm:text-3xl font-extrabold bg-saffron-600 px-3.5 py-1 rounded-xl shadow">
              ₹{detail.price.toLocaleString("en-IN")}
            </div>
          </div>
        </div>

        <div className="p-6 sm:p-8 grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="md:col-span-2 space-y-4">
            <div className="flex flex-wrap items-center gap-2">
              <span className="px-3 py-1 rounded-full bg-green-100 text-green-800 text-xs font-bold">
                {detail.dietary_type}
              </span>
              <span className="px-3 py-1 rounded-full bg-saffron-50 text-saffron-800 text-xs font-semibold">
                {detail.cuisine} · {detail.category}
              </span>
              {detail.mood_tags && (
                <span className="px-3 py-1 rounded-full bg-stone-100 text-stone-600 text-xs">
                  Mood: {detail.mood_tags}
                </span>
              )}
            </div>

            <div className="flex flex-wrap items-center gap-4 text-sm text-stone-600">
              <span className="inline-flex items-center gap-1 font-semibold text-stone-800">
                <MapPin className="w-4 h-4 text-saffron-600" />
                {detail.restaurant.name} ({detail.restaurant.location})
              </span>
              <span className="inline-flex items-center gap-1 font-bold text-amber-700">
                <Star className="w-4 h-4 fill-amber-400 text-amber-500" />
                {detail.average_rating.toFixed(2)} / 5
              </span>
            </div>

            <div className="rounded-2xl bg-amber-50/60 border border-amber-100 p-4">
              <div className="text-xs font-bold uppercase tracking-wider text-stone-500 mb-1">
                Key Ingredients
              </div>
              <p className="text-sm text-stone-700">{detail.ingredients}</p>
            </div>

            <button
              type="button"
              onClick={handleSaveFavorite}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl border border-rose-200 bg-rose-50 text-rose-700 text-xs font-bold hover:bg-rose-100 transition"
            >
              <Heart className="w-4 h-4 fill-rose-500" /> Save to Favorites
            </button>
          </div>

          <form
            onSubmit={handleSubmitReview}
            className="rounded-2xl bg-stone-50 border border-stone-200 p-5 space-y-4 flex flex-col justify-between"
          >
            <div className="space-y-3">
              <h2 className="font-bold text-stone-900 text-base">Rate this Dish</h2>
              <p className="text-xs text-stone-500">
                Your rating immediately retrains the Semantic Ridge, TF-IDF, and KNN models.
              </p>
              <div className="flex items-center gap-2">
                <Rating value={ratingScore} onRate={setRatingScore} size="md" />
                <span className="text-sm font-bold text-stone-800">{ratingScore}/5</span>
              </div>
              <textarea
                rows={3}
                value={reviewText}
                onChange={(e) => setReviewText(e.target.value)}
                placeholder="Share what you liked about the taste, spice, or portion..."
                className="w-full rounded-xl border border-stone-200 bg-white p-3 text-xs focus:outline-none focus:ring-2 focus:ring-saffron-500"
              />
            </div>
            <button
              type="submit"
              className="w-full rounded-xl bg-saffron-600 hover:bg-saffron-700 text-white font-bold py-2.5 text-xs transition"
            >
              Submit Rating &amp; Update AI
            </button>
          </form>
        </div>
      </div>

      {feedbackMsg && (
        <div className="rounded-2xl bg-emerald-50 border border-emerald-200 px-4 py-3 text-xs font-semibold text-emerald-800">
          {feedbackMsg}
        </div>
      )}

      {priceOptions.length > 1 && (
        <section className="rounded-3xl border border-stone-200 bg-white p-6 shadow-sm space-y-3">
          <div className="flex items-center gap-2">
            <Tag className="w-5 h-5 text-saffron-600" />
            <h2 className="text-lg font-bold text-stone-900">Smart Price Comparison Across Restaurants</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
            {priceOptions.map((opt) => (
              <Link
                key={opt.food_id}
                href={`/food/${opt.food_id}`}
                className={`rounded-2xl border p-3.5 flex items-center justify-between transition ${
                  opt.is_current
                    ? "border-saffron-400 bg-saffron-50"
                    : "border-stone-200 hover:bg-stone-50"
                }`}
              >
                <div>
                  <div className="font-bold text-sm text-stone-900">{opt.restaurant}</div>
                  <div className="text-xs text-stone-500">{opt.location}</div>
                </div>
                <div className="text-right">
                  <div className="font-extrabold text-saffron-700">₹{opt.price}</div>
                  <div className="text-[11px] text-amber-700">★ {opt.average_rating}</div>
                </div>
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="space-y-3">
        <div className="flex items-center gap-2">
          <Sparkles className="w-5 h-5 text-saffron-600" />
          <h2 className="text-lg font-bold text-stone-900">Similar Dishes (TF-IDF Cosine Similarity)</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {detail.similar_foods.map((sim) => (
            <Link
              key={sim.food_id}
              href={`/food/${sim.food_id}`}
              className="rounded-2xl border border-stone-200 bg-white overflow-hidden hover:shadow-md transition"
            >
              <img
                src={sim.image_url || "/images/food/dosa.svg"}
                alt={sim.food_name}
                className="w-full h-28 object-cover"
              />
              <div className="p-4 space-y-2">
                <div className="flex justify-between items-start gap-2">
                  <div className="font-bold text-sm text-stone-900">{sim.food_name}</div>
                  <span className="text-xs font-bold text-saffron-700">₹{sim.price}</span>
                </div>
                <div className="text-xs text-stone-500">{sim.restaurant}</div>
                <div className="flex items-center justify-between text-[11px] pt-1">
                  <span className="rounded-full bg-amber-50 text-amber-800 px-2 py-0.5 font-semibold">
                    {Math.round(sim.similarity_score * 100)}% Similar
                  </span>
                  <span className="text-stone-600">★ {sim.average_rating}</span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      </section>

      <section className="rounded-3xl border border-stone-200 bg-white p-6 shadow-sm space-y-3">
        <h2 className="text-lg font-bold text-stone-900">Community Reviews ({detail.reviews.length})</h2>
        {detail.reviews.length === 0 ? (
          <p className="text-xs text-stone-500">No reviews yet. Be the first to rate this dish!</p>
        ) : (
          <div className="space-y-3">
            {detail.reviews.map((rev) => (
              <div key={rev.rating_id} className="border-b border-stone-100 last:border-0 pb-3">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-bold text-stone-800">{rev.user_name}</span>
                  <span className="font-bold text-amber-700">★ {rev.rating}/5</span>
                </div>
                <p className="text-xs text-stone-600 mt-1">{rev.review || "Rated without comment."}</p>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
