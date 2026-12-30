"use client";

import React from "react";
import Link from "next/link";
import { MapPin, Star, UtensilsCrossed } from "lucide-react";
import { RestaurantItem } from "@/services/api";

export function RestaurantCard({ restaurant }: { restaurant: RestaurantItem }) {
  return (
    <div className="rounded-2xl border border-stone-200 bg-white p-4 shadow-sm hover:shadow-md transition flex flex-col justify-between gap-3">
      <div className="space-y-2">
        <div className="flex items-start justify-between gap-2">
          <div>
            <h3 className="font-bold text-stone-900 text-base">{restaurant.name}</h3>
            <p className="text-xs text-stone-500 flex items-center gap-1 mt-0.5">
              <MapPin className="w-3.5 h-3.5 text-saffron-600 shrink-0" />
              <span>{restaurant.location}</span>
            </p>
          </div>
          <span className="inline-flex items-center gap-1 rounded-lg bg-amber-50 px-2 py-1 text-xs font-bold text-amber-800">
            <Star className="w-3.5 h-3.5 fill-amber-400 text-amber-500" />
            {restaurant.average_rating.toFixed(1)}
          </span>
        </div>

        <p className="text-xs text-stone-600 line-clamp-2">{restaurant.description}</p>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span className="rounded-full bg-saffron-50 text-saffron-800 border border-saffron-200 px-2.5 py-0.5 font-medium">
            {restaurant.cuisine}
          </span>
          <span className="rounded-full bg-stone-100 text-stone-700 px-2.5 py-0.5">
            Avg ₹{restaurant.price_range}
          </span>
          {typeof restaurant.distance_km === "number" && (
            <span className="rounded-full bg-emerald-50 text-emerald-800 px-2.5 py-0.5 font-medium">
              {restaurant.distance_km} km away
            </span>
          )}
        </div>
      </div>

      {restaurant.menu && restaurant.menu.length > 0 && (
        <div className="border-t border-stone-100 pt-2.5 space-y-1.5">
          <div className="text-[11px] font-semibold uppercase tracking-wide text-stone-400 flex items-center gap-1">
            <UtensilsCrossed className="w-3 h-3" /> Popular Menu Picks
          </div>
          <div className="space-y-1">
            {restaurant.menu.slice(0, 3).map((dish) => (
              <Link
                key={dish.food_id}
                href={`/food/${dish.food_id}`}
                className="flex items-center justify-between text-xs py-1 px-2 rounded-lg hover:bg-amber-50/70 transition"
              >
                <span className="text-stone-800 font-medium truncate pr-2">
                  {dish.food_name}{" "}
                  <span className="text-[10px] text-stone-400">({dish.dietary_type})</span>
                </span>
                <span className="font-semibold text-stone-700 shrink-0">₹{dish.price}</span>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
