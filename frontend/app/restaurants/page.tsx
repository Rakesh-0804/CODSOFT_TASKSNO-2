"use client";

import React, { useCallback, useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { Compass, LocateFixed } from "lucide-react";
import { apiFetch, RestaurantItem } from "@/services/api";
import { useAuth } from "@/context/AuthContext";
import { RestaurantCard } from "@/components/RestaurantCard";

const LeafletMap = dynamic(() => import("@/components/LeafletMap"), {
  ssr: false,
  loading: () => (
    <div className="w-full h-[380px] rounded-2xl bg-stone-200/60 animate-pulse flex items-center justify-center text-xs text-stone-500">
      Loading OpenStreetMap...
    </div>
  ),
});

const CITY_CENTERS: Record<string, { lat: number; lng: number }> = {
  Kurnool: { lat: 15.8281, lng: 78.0373 },
  Hyderabad: { lat: 17.385, lng: 78.4867 },
  Vijayawada: { lat: 16.5062, lng: 80.648 },
  Tirupati: { lat: 13.6288, lng: 79.4192 },
  Bengaluru: { lat: 12.9716, lng: 77.5946 },
};

export default function RestaurantsDiscoveryPage() {
  const { user } = useAuth();
  const [lat, setLat] = useState(user?.latitude || 15.8281);
  const [lng, setLng] = useState(user?.longitude || 78.0373);
  const [radiusKm, setRadiusKm] = useState(12);
  const [cuisine, setCuisine] = useState("all");
  const [dietary, setDietary] = useState(user?.dietary_type || "all");
  const [maxPrice, setMaxPrice] = useState(1000);
  const [restaurants, setRestaurants] = useState<RestaurantItem[]>([]);
  const [surroundingsNote, setSurroundingsNote] = useState("");
  const [loading, setLoading] = useState(true);
  const [locationLabel, setLocationLabel] = useState(user?.location || "Kurnool");

  const fetchNearby = useCallback(async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams({
        latitude: String(lat),
        longitude: String(lng),
        radius_km: String(radiusKm),
        max_price: String(maxPrice),
      });
      if (cuisine !== "all") params.set("cuisine", cuisine);
      if (dietary !== "all") params.set("dietary", dietary);

      const res = await apiFetch<{ restaurants: RestaurantItem[]; surroundings_note?: string }>(
        `/restaurants/nearby?${params.toString()}`
      );
      setRestaurants(res.restaurants);
      setSurroundingsNote(res.surroundings_note || "");
    } finally {
      setLoading(false);
    }
  }, [lat, lng, radiusKm, maxPrice, cuisine, dietary]);

  useEffect(() => {
    fetchNearby();
  }, [fetchNearby]);

  const handleUseGps = () => {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition((pos) => {
      setLat(Number(pos.coords.latitude.toFixed(6)));
      setLng(Number(pos.coords.longitude.toFixed(6)));
      setLocationLabel("Your GPS Location");
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-stone-900 flex items-center gap-2">
            <Compass className="w-6 h-6 text-saffron-600" /> Nearby Restaurant Discovery
          </h1>
          <p className="text-xs text-stone-500 mt-1">
            Interactive OpenStreetMap + Leaflet discovery centered on {locationLabel} ({restaurants.length} places within {radiusKm} km)
          </p>
        </div>
        <button
          type="button"
          onClick={handleUseGps}
          className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold transition self-start"
        >
          <LocateFixed className="w-4 h-4" /> Use My Current Location
        </button>
      </div>

      <div className="rounded-2xl border border-amber-200 bg-white p-4 shadow-sm space-y-4">
        <div className="flex flex-wrap gap-2">
          {Object.entries(CITY_CENTERS).map(([name, coords]) => (
            <button
              key={name}
              type="button"
              onClick={() => {
                setLat(coords.lat);
                setLng(coords.lng);
                setLocationLabel(name);
              }}
              className={`px-3 py-1.5 rounded-full text-xs font-semibold border transition ${
                locationLabel === name
                  ? "bg-saffron-600 text-white border-saffron-600"
                  : "bg-stone-50 text-stone-700 border-stone-200 hover:bg-amber-50"
              }`}
            >
              {name}
            </button>
          ))}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <div className="flex justify-between text-xs font-medium text-stone-500 mb-1">
              <span>Search Radius</span>
              <span className="font-bold text-saffron-700">{radiusKm} km</span>
            </div>
            <input
              type="range"
              min={2}
              max={25}
              step={1}
              value={radiusKm}
              onChange={(e) => setRadiusKm(Number(e.target.value))}
              className="w-full accent-saffron-600"
            />
          </div>

          <div>
            <div className="flex justify-between text-xs font-medium text-stone-500 mb-1">
              <span>Max Avg Price</span>
              <span className="font-bold text-saffron-700">₹{maxPrice.toLocaleString("en-IN")}</span>
            </div>
            <input
              type="range"
              min={100}
              max={20000}
              step={100}
              value={maxPrice}
              onChange={(e) => setMaxPrice(Number(e.target.value))}
              className="w-full accent-saffron-600"
            />
          </div>

          <div>
            <label className="block text-xs font-medium text-stone-500 mb-1">Cuisine</label>
            <select
              value={cuisine}
              onChange={(e) => setCuisine(e.target.value)}
              className="w-full rounded-xl border border-stone-200 bg-stone-50 px-3 py-2 text-sm"
            >
              <option value="all">All Cuisines</option>
              <option value="South Indian">South Indian</option>
              <option value="North Indian">North Indian</option>
              <option value="Italian">Italian</option>
              <option value="Chinese">Chinese</option>
              <option value="Fast Food">Fast Food</option>
              <option value="Healthy & Salads">Healthy &amp; Salads</option>
              <option value="Desserts & Sweets">Desserts &amp; Sweets</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-stone-500 mb-1">Dietary Menu Available</label>
            <select
              value={dietary}
              onChange={(e) => setDietary(e.target.value)}
              className="w-full rounded-xl border border-stone-200 bg-stone-50 px-3 py-2 text-sm"
            >
              <option value="all">All Dietary Types</option>
              <option value="Veg">Vegetarian</option>
              <option value="Vegan">Vegan</option>
              <option value="Non-Veg">Non-Vegetarian</option>
            </select>
          </div>
        </div>
      </div>

      {surroundingsNote && (
        <div className="rounded-2xl bg-blue-50 border border-blue-200 px-4 py-2.5 text-xs font-medium text-blue-900">
          {surroundingsNote}
        </div>
      )}

      <LeafletMap centerLat={lat} centerLng={lng} restaurants={restaurants} />

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-56 rounded-2xl bg-stone-200/60 animate-pulse" />
          ))}
        </div>
      ) : restaurants.length === 0 ? (
        <div className="rounded-2xl border border-stone-200 bg-white p-8 text-center text-sm text-stone-500">
          No restaurants found within {radiusKm} km of {locationLabel}. Try increasing the search radius!
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {restaurants.map((r) => (
            <RestaurantCard key={r.restaurant_id} restaurant={r} />
          ))}
        </div>
      )}
    </div>
  );
}
