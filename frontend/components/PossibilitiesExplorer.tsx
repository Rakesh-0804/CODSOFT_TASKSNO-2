"use client";

import React, { useState } from "react";
import Link from "next/link";
import { Compass, Layers, Sparkles, Tag, UtensilsCrossed } from "lucide-react";
import { PossibilitiesPayload } from "@/services/api";

export function PossibilitiesExplorer({ possibilities }: { possibilities: PossibilitiesPayload | null }) {
  const [tab, setTab] = useState<"combos" | "cross" | "value" | "feast">("combos");

  if (!possibilities) return null;

  const counts = possibilities.possibility_counts;

  return (
    <section className="rounded-3xl border border-amber-200 bg-white p-5 sm:p-6 shadow-sm space-y-5">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div>
          <div className="inline-flex items-center gap-1.5 text-xs font-extrabold uppercase tracking-wider text-saffron-700">
            <Layers className="w-4 h-4" /> AI Combinatorial Possibility Explorer
          </div>
          <h2 className="text-xl font-bold text-stone-900 mt-0.5">
            Every Possibility Analyzed From Your Options
          </h2>
          <p className="text-xs text-stone-500">
            Analyzed {counts.total_single_dishes} compatible dishes and generated{" "}
            {counts.total_meal_combos_within_budget} multi-course meal combinations inside your budget.
          </p>
        </div>

        <div className="flex flex-wrap gap-1.5">
          {[
            { id: "combos", label: `Meal Combos (${possibilities.meal_combos.length})` },
            { id: "cross", label: `Cross-Cuisine (${possibilities.cross_cuisine_discoveries.length})` },
            { id: "value", label: `Best Value (${possibilities.best_value_picks.length})` },
            ...(possibilities.group_feast_options.length > 0
              ? [{ id: "feast", label: `Group Feasts (${possibilities.group_feast_options.length})` }]
              : []),
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id as typeof tab)}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold border transition ${
                tab === t.id
                  ? "bg-saffron-600 text-white border-saffron-600"
                  : "bg-amber-50 text-stone-700 border-amber-200 hover:bg-amber-100"
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* Possibility distribution chips */}
      <div className="flex flex-wrap gap-1.5 text-[11px]">
        {Object.entries(counts.by_cuisine).map(([cuisine, count]) => (
          <span key={cuisine} className="rounded-full bg-stone-100 text-stone-700 px-2.5 py-0.5 font-medium">
            {cuisine}: <strong>{count}</strong>
          </span>
        ))}
      </div>

      {/* Tab: Multi-Course Meal Combos */}
      {tab === "combos" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {possibilities.meal_combos.length === 0 ? (
            <p className="text-xs text-stone-500 col-span-full">
              Increase your budget slightly to unlock 2-course meal combinations.
            </p>
          ) : (
            possibilities.meal_combos.map((combo, idx) => (
              <div
                key={`${combo.title}-${idx}`}
                className="rounded-2xl border border-amber-200/80 bg-amber-50/40 p-4 space-y-2.5"
              >
                <div className="flex items-start justify-between gap-2">
                  <div className="font-bold text-sm text-stone-900 flex items-center gap-1.5">
                    <UtensilsCrossed className="w-4 h-4 text-saffron-600 shrink-0" />
                    <span className="line-clamp-2">{combo.title}</span>
                  </div>
                  <span className="rounded-lg bg-saffron-600 text-white px-2 py-0.5 text-xs font-extrabold shrink-0">
                    ₹{combo.total_price.toLocaleString("en-IN")}
                  </span>
                </div>
                <div className="space-y-1">
                  {combo.items.map((it) => (
                    <Link
                      key={it.food_id}
                      href={`/food/${it.food_id}`}
                      className="flex items-center justify-between text-xs bg-white rounded-xl px-2.5 py-1.5 border border-stone-100 hover:border-saffron-300 transition"
                    >
                      <span className="font-medium text-stone-800 truncate pr-2">
                        {it.food_name} <span className="text-stone-400">({it.restaurant})</span>
                      </span>
                      <span className="font-semibold text-stone-700 shrink-0">₹{it.price}</span>
                    </Link>
                  ))}
                </div>
                <div className="flex items-center justify-between text-[11px] text-stone-500">
                  <span>
                    {combo.same_outlet ? "Same outlet combo" : "Nearby multi-stop pairing"}
                  </span>
                  <span className="font-semibold text-emerald-700">
                    Saves ₹{combo.budget_remaining.toLocaleString("en-IN")}
                  </span>
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {/* Tab: Cross-Cuisine Discoveries */}
      {tab === "cross" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {possibilities.cross_cuisine_discoveries.map((item) => (
            <Link
              key={item.food_id}
              href={`/food/${item.food_id}`}
              className="rounded-2xl border border-stone-200 p-3.5 hover:shadow-md transition flex items-center gap-3"
            >
              <img
                src={item.image_url || "/images/food/dosa.svg"}
                alt={item.food_name}
                className="w-16 h-16 rounded-xl object-cover shrink-0"
              />
              <div className="min-w-0 flex-1 space-y-1">
                <div className="font-bold text-sm text-stone-900 truncate">{item.food_name}</div>
                <div className="text-xs text-stone-500 truncate">
                  {item.cuisine} · {item.restaurant}
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <span className="font-bold text-saffron-700">₹{item.price}</span>
                  <span className="inline-flex items-center gap-0.5 text-emerald-700 font-semibold">
                    <Compass className="w-3 h-3" /> {Math.round(item.taste_score * 100)}% Taste Bridge
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}

      {/* Tab: Best Value Picks */}
      {tab === "value" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {possibilities.best_value_picks.map((item) => (
            <Link
              key={item.food_id}
              href={`/food/${item.food_id}`}
              className="rounded-2xl border border-stone-200 p-3.5 hover:shadow-md transition flex items-center gap-3"
            >
              <img
                src={item.image_url || "/images/food/dosa.svg"}
                alt={item.food_name}
                className="w-16 h-16 rounded-xl object-cover shrink-0"
              />
              <div className="min-w-0 flex-1 space-y-1">
                <div className="font-bold text-sm text-stone-900 truncate">{item.food_name}</div>
                <div className="text-xs text-stone-500 truncate">{item.restaurant}</div>
                <div className="flex items-center gap-2 text-xs">
                  <span className="inline-flex items-center gap-0.5 font-bold text-emerald-700">
                    <Tag className="w-3 h-3" /> ₹{item.price}
                  </span>
                  <span className="text-amber-700 font-semibold">★ {item.average_rating}</span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}

      {/* Tab: Group Feast & Catering */}
      {tab === "feast" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {possibilities.group_feast_options.map((item) => (
            <Link
              key={item.food_id}
              href={`/food/${item.food_id}`}
              className="rounded-2xl border border-amber-300 bg-amber-50/40 p-3.5 hover:shadow-md transition flex items-center gap-3"
            >
              <img
                src={item.image_url || "/images/food/thali-meals.svg"}
                alt={item.food_name}
                className="w-16 h-16 rounded-xl object-cover shrink-0"
              />
              <div className="min-w-0 flex-1 space-y-1">
                <div className="font-bold text-sm text-stone-900 line-clamp-2">{item.food_name}</div>
                <div className="text-xs text-stone-500 truncate">{item.restaurant}</div>
                <div className="flex items-center gap-2 text-xs">
                  <span className="font-extrabold text-saffron-700">
                    ₹{item.price.toLocaleString("en-IN")}
                  </span>
                  <span className="inline-flex items-center gap-0.5 text-amber-700 font-semibold">
                    <Sparkles className="w-3 h-3" /> ★ {item.average_rating}
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </section>
  );
}
