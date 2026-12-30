"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Heart, MapPin, Sparkles, Star, Store } from "lucide-react";
import { Rating } from "@/components/Rating";
import { RecommendationItem } from "@/services/api";

function dietaryBadgeClass(dietary: string): string {
  if (dietary === "Vegan") return "bg-emerald-100 text-emerald-900 border-emerald-300";
  if (dietary === "Veg") return "bg-green-100 text-green-900 border-green-300";
  return "bg-rose-100 text-rose-900 border-rose-300";
}

function fallbackImageForCuisine(cuisine: string): string {
  const c = cuisine.toLowerCase();
  if (c.includes("south")) return "/images/food/dosa.svg";
  if (c.includes("north")) return "/images/food/curry-naan.jpg";
  if (c.includes("italian")) return "/images/food/pizza.jpg";
  if (c.includes("chinese")) return "/images/food/chinese-wok.jpg";
  if (c.includes("fast")) return "/images/food/burger-wrap.svg";
  if (c.includes("healthy")) return "/images/food/salad-bowl.svg";
  if (c.includes("dessert")) return "/images/food/gulab-jamun.svg";
  return "/images/food/biryani.jpg";
}

interface FoodCardProps {
  item: RecommendationItem | {
    food_id: number;
    food_name: string;
    restaurant_id: number;
    restaurant: string;
    restaurant_location?: string;
    city?: string;
    cuisine: string;
    price: number;
    dietary_type: string;
    image_url?: string;
    average_rating: number;
    distance_km?: number | null;
    recommendation_score?: number;
    taste_score?: number;
    collaborative_score?: number;
    semantic_score?: number;
    budget_score?: number;
    location_score?: number;
    reason?: string;
  };
  onRate?: (foodId: number, rating: number) => Promise<void> | void;
  onFavorite?: (foodId: number, restaurantId: number) => Promise<void> | void;
  isFavorited?: boolean;
}

export function FoodCard({ item, onRate, onFavorite, isFavorited = false }: FoodCardProps) {
  const [userRating, setUserRating] = useState(0);
  const [saving, setSaving] = useState(false);

  const imgSrc = item.image_url || fallbackImageForCuisine(item.cuisine);
  const hasMlScore = typeof item.recommendation_score === "number";

  const handleRate = async (score: number) => {
    if (!onRate) return;
    setUserRating(score);
    setSaving(true);
    try {
      await onRate(item.food_id, score);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="group flex flex-col justify-between rounded-2xl border border-stone-200/90 bg-white overflow-hidden shadow-sm hover:shadow-lg transition-all">
      <div>
        <Link href={`/food/${item.food_id}`} className="relative block h-40 overflow-hidden bg-amber-50">
          <img
            src={imgSrc}
            alt={item.food_name}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/45 via-transparent to-black/15" />

          <div className="absolute top-2.5 left-2.5">
            <span
              className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold border shadow-sm ${dietaryBadgeClass(
                item.dietary_type
              )}`}
            >
              {item.dietary_type}
            </span>
          </div>

          {hasMlScore && (
            <div className="absolute top-2.5 right-2.5">
              <span className="inline-flex items-center gap-1 rounded-full bg-stone-950/90 text-amber-300 px-2.5 py-1 text-[11px] font-extrabold shadow-md border border-amber-400/40">
                <Sparkles className="w-3 h-3" />
                {Math.round((item.recommendation_score ?? 0) * 100)}% AI Match
              </span>
            </div>
          )}

          <div className="absolute bottom-2 left-2.5 right-2.5 flex items-center justify-between text-white text-xs font-bold">
            <span className="rounded-lg bg-black/60 backdrop-blur-sm px-2 py-0.5">
              {item.cuisine}
            </span>
            <span className="rounded-lg bg-saffron-600 px-2.5 py-0.5 shadow">
              ₹{item.price.toLocaleString("en-IN")}
            </span>
          </div>
        </Link>

        <div className="p-4 space-y-2.5">
          <div>
            <Link
              href={`/food/${item.food_id}`}
              className="font-bold text-stone-900 hover:text-saffron-700 transition line-clamp-1 text-base"
            >
              {item.food_name}
            </Link>
            <p className="text-xs text-stone-500 flex items-center gap-1 mt-0.5">
              <Store className="w-3.5 h-3.5 text-saffron-600 shrink-0" />
              <span className="truncate">{item.restaurant}</span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs text-stone-600">
            <span className="inline-flex items-center gap-1 rounded-md bg-amber-50 px-2 py-0.5 font-semibold text-amber-800">
              <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-500" />
              {item.average_rating.toFixed(1)}
            </span>
            {typeof item.distance_km === "number" && (
              <span className="inline-flex items-center gap-1 rounded-md bg-sky-50 text-sky-800 px-2 py-0.5 font-medium">
                <MapPin className="w-3 h-3 text-sky-600" />
                {item.distance_km} km away
              </span>
            )}
          </div>

          {item.reason && (
            <div className="flex items-start gap-1.5 text-xs font-medium text-saffron-950 bg-gradient-to-r from-amber-50 to-orange-50 border border-amber-300/80 rounded-xl px-2.5 py-2">
              <Sparkles className="w-3.5 h-3.5 text-saffron-600 shrink-0 mt-0.5" />
              <span>{item.reason}</span>
            </div>
          )}

          {hasMlScore &&
            typeof item.taste_score === "number" &&
            typeof item.collaborative_score === "number" && (
              <div className="grid grid-cols-5 gap-1 pt-0.5 text-[10px] text-center text-stone-500">
                <div className="rounded-lg bg-stone-50 border border-stone-100 py-1">
                  <div className="font-bold text-stone-800">
                    {Math.round((item.taste_score ?? 0) * 100)}%
                  </div>
                  <div>Taste</div>
                </div>
                <div className="rounded-lg bg-stone-50 border border-stone-100 py-1">
                  <div className="font-bold text-stone-800">
                    {Math.round((item.collaborative_score ?? 0) * 100)}%
                  </div>
                  <div>Peers</div>
                </div>
                <div className="rounded-lg bg-stone-50 border border-stone-100 py-1">
                  <div className="font-bold text-stone-800">
                    {Math.round((item.semantic_score ?? 0) * 100)}%
                  </div>
                  <div>SVD AI</div>
                </div>
                <div className="rounded-lg bg-stone-50 border border-stone-100 py-1">
                  <div className="font-bold text-stone-800">
                    {Math.round((item.budget_score ?? 0) * 100)}%
                  </div>
                  <div>Budget</div>
                </div>
                <div className="rounded-lg bg-stone-50 border border-stone-100 py-1">
                  <div className="font-bold text-stone-800">
                    {Math.round((item.location_score ?? 0) * 100)}%
                  </div>
                  <div>Near</div>
                </div>
              </div>
            )}
        </div>
      </div>

      <div className="px-4 py-3 border-t border-stone-100 bg-stone-50/70 flex items-center justify-between gap-2">
        {onRate ? (
          <div className="flex items-center gap-1.5">
            <span className="text-[11px] font-medium text-stone-500">
              {saving ? "Updating AI..." : userRating ? "Rated:" : "Rate:"}
            </span>
            <Rating value={userRating} onRate={handleRate} disabled={saving} />
          </div>
        ) : (
          <Link
            href={`/food/${item.food_id}`}
            className="text-xs font-semibold text-saffron-700 hover:underline"
          >
            View Dish →
          </Link>
        )}

        <div className="flex items-center gap-2">
          {onFavorite && (
            <button
              type="button"
              onClick={() => onFavorite(item.food_id, item.restaurant_id)}
              aria-label="Save to favorites"
              className={`p-1.5 rounded-full border transition ${
                isFavorited
                  ? "bg-rose-50 border-rose-200 text-rose-600"
                  : "bg-white border-stone-200 text-stone-400 hover:text-rose-500"
              }`}
            >
              <Heart className={`w-4 h-4 ${isFavorited ? "fill-rose-500" : ""}`} />
            </button>
          )}
          <Link
            href={`/food/${item.food_id}`}
            className="text-xs font-semibold text-stone-700 hover:text-saffron-700"
          >
            Details
          </Link>
        </div>
      </div>
    </div>
  );
}
