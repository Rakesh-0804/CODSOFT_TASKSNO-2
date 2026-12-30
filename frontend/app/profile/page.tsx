"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { Award, History, Settings, User as UserIcon } from "lucide-react";
import { apiFetch, RecommendationItem, UserPreferences } from "@/services/api";
import { useAuth } from "@/context/AuthContext";

interface UserRatingHistory {
  rating_id: number;
  food_id: number;
  food_name: string;
  cuisine: string;
  price: number;
  restaurant_name: string;
  rating: number;
  review: string;
  created_at: string;
}

export default function ProfilePage() {
  const { user, loginDemoUser } = useAuth();
  const activeUserId = user?.user_id || 1;

  const [prefs, setPrefs] = useState<UserPreferences | null>(null);
  const [ratings, setRatings] = useState<UserRatingHistory[]>([]);
  const [historyRecs, setHistoryRecs] = useState<RecommendationItem[]>([]);

  useEffect(() => {
    Promise.all([
      apiFetch<UserPreferences>(`/preferences?user_id=${activeUserId}`),
      apiFetch<{ ratings: UserRatingHistory[] }>(`/ratings/user/${activeUserId}`),
      apiFetch<{ recommendations: RecommendationItem[] }>(`/recommendations/${activeUserId}?top_k=5`),
    ])
      .then(([p, r, h]) => {
        setPrefs(p);
        setRatings(r.ratings);
        setHistoryRecs(h.recommendations);
      })
      .catch(() => {});
  }, [activeUserId]);

  return (
    <div className="max-w-5xl mx-auto space-y-8">
      <div className="rounded-3xl border border-amber-200 bg-white p-6 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="w-14 h-14 rounded-2xl bg-saffron-100 text-saffron-800 flex items-center justify-center">
            <UserIcon className="w-7 h-7" />
          </div>
          <div>
            <h1 className="text-2xl font-extrabold text-stone-900">
              {user ? user.name : "Ananya Reddy (Demo Profile)"}
            </h1>
            <p className="text-xs text-stone-500">
              {user ? user.email : "ananya@foodwise.ai"} · {prefs?.location_name || "Kurnool"} ·{" "}
              {prefs?.dietary_preference || "Veg"} · Max Budget ₹{(prefs?.budget_max || 200).toLocaleString("en-IN")}
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          {!user && (
            <button
              type="button"
              onClick={() => loginDemoUser()}
              className="px-4 py-2 rounded-xl bg-amber-100 text-saffron-900 text-xs font-bold"
            >
              Activate Demo Session
            </button>
          )}
          <Link
            href="/preferences"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-saffron-600 text-white text-xs font-bold hover:bg-saffron-700"
          >
            <Settings className="w-4 h-4" /> Edit Preferences
          </Link>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="rounded-3xl border border-stone-200 bg-white p-6 shadow-sm space-y-3">
          <div className="flex items-center gap-2">
            <Award className="w-5 h-5 text-saffron-600" />
            <h2 className="font-bold text-stone-900">Learned Food Preferences</h2>
          </div>
          <dl className="space-y-2 text-sm">
            <div className="flex justify-between py-1.5 border-b border-stone-100">
              <dt className="text-stone-500">Favourite Cuisines</dt>
              <dd className="font-semibold text-stone-900 text-right">{prefs?.favourite_cuisine || "South Indian"}</dd>
            </div>
            <div className="flex justify-between py-1.5 border-b border-stone-100">
              <dt className="text-stone-500">Dietary Rule</dt>
              <dd className="font-semibold text-emerald-700">{prefs?.dietary_preference || "Veg"}</dd>
            </div>
            <div className="flex justify-between py-1.5 border-b border-stone-100">
              <dt className="text-stone-500">Budget Range</dt>
              <dd className="font-semibold text-stone-900">
                ₹{(prefs?.budget_min || 50).toLocaleString("en-IN")} – ₹{(prefs?.budget_max || 200).toLocaleString("en-IN")}
              </dd>
            </div>
            <div className="flex justify-between py-1.5">
              <dt className="text-stone-500">Location</dt>
              <dd className="font-semibold text-stone-900">{prefs?.location_name || "Kurnool"}</dd>
            </div>
          </dl>
        </div>

        <div className="rounded-3xl border border-stone-200 bg-white p-6 shadow-sm space-y-3">
          <h2 className="font-bold text-stone-900">Top 5 Recommendation Snapshot</h2>
          <div className="space-y-2">
            {historyRecs.map((item, idx) => (
              <Link
                key={item.food_id}
                href={`/food/${item.food_id}`}
                className="flex items-center justify-between text-xs rounded-xl bg-stone-50 hover:bg-amber-50 px-3 py-2.5 transition"
              >
                <div>
                  <span className="font-bold text-saffron-700 mr-2">#{idx + 1}</span>
                  <span className="font-semibold text-stone-900">{item.food_name}</span>
                  <span className="text-stone-500 ml-1">at {item.restaurant}</span>
                </div>
                <span className="font-bold text-stone-700">
                  {Math.round(item.recommendation_score * 100)}% · ₹{item.price}
                </span>
              </Link>
            ))}
          </div>
        </div>
      </div>

      <section className="rounded-3xl border border-stone-200 bg-white p-6 shadow-sm space-y-4">
        <div className="flex items-center gap-2">
          <History className="w-5 h-5 text-saffron-600" />
          <h2 className="text-lg font-bold text-stone-900">Rating History ({ratings.length})</h2>
        </div>
        {ratings.length === 0 ? (
          <p className="text-xs text-stone-500">No ratings submitted yet.</p>
        ) : (
          <div className="space-y-2.5">
            {ratings.map((rt) => (
              <Link
                key={rt.rating_id}
                href={`/food/${rt.food_id}`}
                className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 rounded-2xl border border-stone-100 bg-stone-50/70 p-3.5 hover:bg-amber-50/60 transition"
              >
                <div>
                  <div className="font-bold text-sm text-stone-900">
                    {rt.food_name}{" "}
                    <span className="text-xs font-normal text-stone-500">
                      at {rt.restaurant_name} · ₹{rt.price}
                    </span>
                  </div>
                  {rt.review && <p className="text-xs text-stone-600 mt-0.5">&ldquo;{rt.review}&rdquo;</p>}
                </div>
                <span className="px-3 py-1 rounded-full bg-amber-100 text-amber-900 text-xs font-extrabold self-start sm:self-center">
                  ★ {rt.rating}/5
                </span>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
