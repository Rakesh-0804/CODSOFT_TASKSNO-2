"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { Heart, Trash2 } from "lucide-react";
import { apiFetch } from "@/services/api";
import { useAuth } from "@/context/AuthContext";

interface FavoriteEntry {
  favorite_id: number;
  food_id: number | null;
  restaurant_id: number | null;
  food_name: string | null;
  cuisine: string | null;
  price: number | null;
  dietary_type: string | null;
  average_rating: number | null;
  restaurant_name: string | null;
  restaurant_location: string | null;
}

export default function FavoritesPage() {
  const { user } = useAuth();
  const activeUserId = user?.user_id || 1;
  const [favorites, setFavorites] = useState<FavoriteEntry[]>([]);

  const loadFavorites = useCallback(async () => {
    const res = await apiFetch<{ favorites: FavoriteEntry[] }>(`/favorites?user_id=${activeUserId}`);
    setFavorites(res.favorites);
  }, [activeUserId]);

  useEffect(() => {
    loadFavorites();
  }, [loadFavorites]);

  const handleRemove = async (favId: number) => {
    await apiFetch(`/favorites/${favId}?user_id=${activeUserId}`, { method: "DELETE" });
    await loadFavorites();
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-stone-900 flex items-center gap-2">
          <Heart className="w-6 h-6 text-rose-500 fill-rose-500" /> Saved Favorites
        </h1>
        <p className="text-xs text-stone-500 mt-1">Your bookmarked dishes and restaurants</p>
      </div>

      {favorites.length === 0 ? (
        <div className="rounded-3xl border border-stone-200 bg-white p-10 text-center space-y-3">
          <p className="text-sm text-stone-500">You haven&apos;t saved any favorite dishes yet.</p>
          <Link
            href="/dashboard"
            className="inline-block px-5 py-2.5 rounded-xl bg-saffron-600 text-white text-xs font-bold"
          >
            Browse Recommendations
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {favorites.map((fav) => (
            <div
              key={fav.favorite_id}
              className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm flex items-center justify-between gap-3"
            >
              <div className="space-y-1">
                {fav.food_id ? (
                  <Link href={`/food/${fav.food_id}`} className="font-bold text-stone-900 hover:text-saffron-700">
                    {fav.food_name}
                  </Link>
                ) : (
                  <div className="font-bold text-stone-900">{fav.restaurant_name}</div>
                )}
                <div className="text-xs text-stone-500">
                  {fav.restaurant_name} · {fav.restaurant_location}
                </div>
                <div className="flex items-center gap-2 text-xs">
                  {fav.cuisine && <span className="bg-amber-50 text-saffron-800 px-2 py-0.5 rounded-md">{fav.cuisine}</span>}
                  {fav.price && <span className="font-bold text-stone-800">₹{fav.price}</span>}
                  {fav.average_rating && <span className="text-amber-700">★ {fav.average_rating}</span>}
                </div>
              </div>
              <button
                type="button"
                onClick={() => handleRemove(fav.favorite_id)}
                className="p-2 rounded-xl text-stone-400 hover:text-rose-600 hover:bg-rose-50 transition"
                aria-label="Remove favorite"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
