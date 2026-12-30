"use client";

import React from "react";
import { LocateFixed, SlidersHorizontal } from "lucide-react";

export interface FilterState {
  mood: string;
  cuisine: string;
  dietary: string;
  budgetMax: number;
  city: string;
  maxDistanceKm: number | null;
  sortBy: "score" | "distance" | "price";
}

const MOODS = [
  { id: "all", label: "All Moods", emoji: "✨" },
  { id: "comfort", label: "Comfort Food", emoji: "🥘" },
  { id: "spicy", label: "Spicy", emoji: "🌶️" },
  { id: "healthy", label: "Healthy", emoji: "🥗" },
  { id: "sweet", label: "Sweet", emoji: "🍮" },
];

const DIETARY_PILLS = [
  { id: "all", label: "All Diets" },
  { id: "Veg", label: "Veg" },
  { id: "Vegan", label: "Vegan" },
  { id: "Non-Veg", label: "Non-Veg" },
];

const CUISINES = [
  "all",
  "South Indian",
  "North Indian",
  "Italian",
  "Chinese",
  "Fast Food",
  "Healthy & Salads",
  "Desserts & Sweets",
];

const CITIES = ["all", "Kurnool", "Hyderabad", "Vijayawada", "Tirupati", "Bengaluru"];
const BUDGET_PRESETS = [200, 500, 1500, 5000, 10000, 20000];

export function Filters({
  filters,
  onChange,
  onUseGps,
  gpsActive = false,
  gpsLabel = "",
}: {
  filters: FilterState;
  onChange: (next: FilterState) => void;
  onUseGps?: () => void;
  gpsActive?: boolean;
  gpsLabel?: string;
}) {
  return (
    <div className="rounded-2xl border border-amber-200/80 bg-white p-4 shadow-sm space-y-4">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-1.5">
          <span className="inline-flex items-center gap-1.5 text-xs font-bold text-stone-700 mr-1">
            <SlidersHorizontal className="w-3.5 h-3.5 text-saffron-600" /> Mood:
          </span>
          {MOODS.map((m) => {
            const active = filters.mood === m.id;
            return (
              <button
                key={m.id}
                type="button"
                onClick={() => onChange({ ...filters, mood: m.id })}
                className={`px-3 py-1.5 rounded-full text-xs font-semibold transition ${
                  active
                    ? "bg-saffron-600 text-white shadow-sm"
                    : "bg-amber-50 text-stone-700 hover:bg-amber-100"
                }`}
              >
                {m.emoji} {m.label}
              </button>
            );
          })}
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <span className="text-xs font-bold text-stone-700 mr-1">Diet:</span>
          {DIETARY_PILLS.map((d) => {
            const active = filters.dietary === d.id;
            return (
              <button
                key={d.id}
                type="button"
                onClick={() => onChange({ ...filters, dietary: d.id })}
                className={`px-3 py-1.5 rounded-full text-xs font-semibold border transition ${
                  active
                    ? d.id === "Non-Veg"
                      ? "bg-rose-600 text-white border-rose-600"
                      : "bg-basil-600 text-white border-basil-600"
                    : "bg-stone-50 text-stone-700 border-stone-200 hover:bg-stone-100"
                }`}
              >
                {d.label}
              </button>
            );
          })}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 pt-1">
        <div>
          <label className="block text-xs font-medium text-stone-500 mb-1">Cuisine</label>
          <select
            value={filters.cuisine}
            onChange={(e) => onChange({ ...filters, cuisine: e.target.value })}
            className="w-full rounded-xl border border-stone-200 bg-stone-50 px-3 py-2 text-sm text-stone-800 focus:outline-none focus:ring-2 focus:ring-saffron-500"
          >
            {CUISINES.map((c) => (
              <option key={c} value={c}>
                {c === "all" ? "All Cuisines" : c}
              </option>
            ))}
          </select>
        </div>

        <div>
          <div className="flex items-center justify-between mb-1">
            <label className="block text-xs font-medium text-stone-500">Location / City</label>
            {onUseGps && (
              <button
                type="button"
                onClick={onUseGps}
                className={`inline-flex items-center gap-1 text-[11px] font-bold ${
                  gpsActive ? "text-blue-700" : "text-saffron-700 hover:underline"
                }`}
              >
                <LocateFixed className="w-3 h-3" />
                {gpsActive ? "GPS On" : "Use GPS"}
              </button>
            )}
          </div>
          <select
            value={filters.city}
            onChange={(e) => onChange({ ...filters, city: e.target.value })}
            className="w-full rounded-xl border border-stone-200 bg-stone-50 px-3 py-2 text-sm text-stone-800 focus:outline-none focus:ring-2 focus:ring-saffron-500"
          >
            {CITIES.map((city) => (
              <option key={city} value={city}>
                {city === "all" ? (gpsLabel ? `Near ${gpsLabel}` : "All Cities / Nearby") : city}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-stone-500 mb-1">How Far (Distance)</label>
          <select
            value={filters.maxDistanceKm ?? "any"}
            onChange={(e) =>
              onChange({
                ...filters,
                maxDistanceKm: e.target.value === "any" ? null : Number(e.target.value),
              })
            }
            className="w-full rounded-xl border border-stone-200 bg-stone-50 px-3 py-2 text-sm text-stone-800 focus:outline-none focus:ring-2 focus:ring-saffron-500"
          >
            <option value="any">Any Distance</option>
            <option value="2">Within 2 km</option>
            <option value="5">Within 5 km</option>
            <option value="10">Within 10 km</option>
            <option value="25">Within 25 km</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-stone-500 mb-1">Sort Results</label>
          <select
            value={filters.sortBy}
            onChange={(e) =>
              onChange({ ...filters, sortBy: e.target.value as FilterState["sortBy"] })
            }
            className="w-full rounded-xl border border-stone-200 bg-stone-50 px-3 py-2 text-sm text-stone-800 focus:outline-none focus:ring-2 focus:ring-saffron-500"
          >
            <option value="score">Best AI Match</option>
            <option value="distance">Nearest First</option>
            <option value="price">Lowest Price</option>
          </select>
        </div>

        <div>
          <div className="flex justify-between items-center text-xs font-medium text-stone-500 mb-1">
            <span>Max Budget (up to ₹20K)</span>
            <input
              type="number"
              min={50}
              max={50000}
              step={50}
              value={filters.budgetMax}
              onChange={(e) =>
                onChange({
                  ...filters,
                  budgetMax: Math.max(50, Math.min(50000, Number(e.target.value) || 200)),
                })
              }
              className="w-20 rounded-lg border border-amber-200 bg-amber-50 px-2 py-0.5 text-right text-xs font-bold text-saffron-800"
            />
          </div>
          <input
            type="range"
            min={50}
            max={20000}
            step={50}
            value={Math.min(20000, filters.budgetMax)}
            onChange={(e) => onChange({ ...filters, budgetMax: Number(e.target.value) })}
            className="w-full accent-saffron-600 mt-1"
          />
          <div className="flex flex-wrap gap-1 mt-1">
            {BUDGET_PRESETS.map((amt) => (
              <button
                key={amt}
                type="button"
                onClick={() => onChange({ ...filters, budgetMax: amt })}
                className={`px-1.5 py-0.5 rounded text-[10px] font-semibold border ${
                  filters.budgetMax === amt
                    ? "bg-saffron-600 text-white border-saffron-600"
                    : "bg-stone-50 text-stone-600 border-stone-200 hover:bg-amber-50"
                }`}
              >
                {amt >= 1000 ? `₹${amt / 1000}K` : `₹${amt}`}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
