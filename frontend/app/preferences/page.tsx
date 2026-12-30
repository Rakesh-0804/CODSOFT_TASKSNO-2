"use client";

import React, { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Check, MapPin, Save } from "lucide-react";
import { apiFetch, UserPreferences } from "@/services/api";
import { useAuth } from "@/context/AuthContext";

const CUISINES = [
  "South Indian",
  "North Indian",
  "Italian",
  "Chinese",
  "Fast Food",
  "Healthy & Salads",
  "Desserts & Sweets",
];

const STARTER_DISHES = [
  "Masala Dosa",
  "Idli Vada Combo",
  "Ven Pongal",
  "Paneer Butter Masala",
  "Veg Dum Biryani",
  "Hyderabadi Chicken Biryani",
  "Margherita Pizza",
  "Veg Hakka Noodles",
  "Quinoa Chickpea Power Bowl",
  "Warm Gulab Jamun",
];

const CITY_PRESETS: Record<string, { lat: number; lng: number }> = {
  Kurnool: { lat: 15.8281, lng: 78.0373 },
  Hyderabad: { lat: 17.385, lng: 78.4867 },
  Vijayawada: { lat: 16.5062, lng: 80.648 },
  Tirupati: { lat: 13.6288, lng: 79.4192 },
  Bengaluru: { lat: 12.9716, lng: 77.5946 },
};

export default function PreferencesPage() {
  const router = useRouter();
  const { user, refreshUser } = useAuth();
  const activeUserId = user?.user_id || 1;

  const [cuisines, setCuisines] = useState<string[]>(["South Indian"]);
  const [dishes, setDishes] = useState<string[]>(["Masala Dosa", "Idli Vada Combo"]);
  const [dietary, setDietary] = useState("Veg");
  const [budgetMin, setBudgetMin] = useState(50);
  const [budgetMax, setBudgetMax] = useState(200);
  const [city, setCity] = useState("Kurnool");
  const [lat, setLat] = useState(15.8281);
  const [lng, setLng] = useState(78.0373);
  const [savedMsg, setSavedMsg] = useState("");

  useEffect(() => {
    apiFetch<UserPreferences>(`/preferences?user_id=${activeUserId}`)
      .then((p) => {
        setCuisines(p.favourite_cuisine.split(",").map((s) => s.trim()).filter(Boolean));
        setDishes(p.favourite_dishes.split(",").map((s) => s.trim()).filter(Boolean));
        setDietary(p.dietary_preference || "Veg");
        setBudgetMin(p.budget_min || 50);
        setBudgetMax(p.budget_max || 200);
        setCity(p.location_name || "Kurnool");
        setLat(p.latitude || 15.8281);
        setLng(p.longitude || 78.0373);
      })
      .catch(() => {});
  }, [activeUserId]);

  const toggleItem = (list: string[], setList: (v: string[]) => void, val: string) => {
    setList(list.includes(val) ? list.filter((x) => x !== val) : [...list, val]);
  };

  const detectBrowserLocation = () => {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition((pos) => {
      setLat(Number(pos.coords.latitude.toFixed(6)));
      setLng(Number(pos.coords.longitude.toFixed(6)));
      setCity("Current GPS Location");
    });
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavedMsg("");
    await apiFetch<UserPreferences>(`/preferences?user_id=${activeUserId}`, {
      method: "PUT",
      body: JSON.stringify({
        favourite_cuisine: cuisines.join(", "),
        favourite_dishes: dishes.join(", "),
        dietary_preference: dietary,
        budget_min: budgetMin,
        budget_max: budgetMax,
        location_name: city,
        latitude: lat,
        longitude: lng,
      }),
    });
    await refreshUser();
    setSavedMsg("Preferences saved! Redirecting to your updated AI recommendations...");
    setTimeout(() => router.push("/dashboard"), 800);
  };

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-extrabold text-stone-900">Taste &amp; Dietary Preferences</h1>
        <p className="text-xs text-stone-500 mt-1">
          Configure your culinary profile. Dietary restrictions are enforced as strict hard filters.
        </p>
      </div>

      <form onSubmit={handleSave} className="rounded-3xl border border-amber-200 bg-white p-6 shadow-sm space-y-6">
        <div>
          <label className="block text-sm font-bold text-stone-800 mb-2">Dietary Preference</label>
          <div className="grid grid-cols-3 gap-3">
            {["Veg", "Vegan", "Non-Veg"].map((d) => (
              <button
                key={d}
                type="button"
                onClick={() => setDietary(d)}
                className={`py-2.5 rounded-xl border text-sm font-semibold transition ${
                  dietary === d
                    ? "bg-basil-600 text-white border-basil-600"
                    : "bg-stone-50 text-stone-700 border-stone-200 hover:bg-basil-50"
                }`}
              >
                {d}
              </button>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-sm font-bold text-stone-800 mb-2">Favourite Cuisines</label>
          <div className="flex flex-wrap gap-2">
            {CUISINES.map((c) => {
              const active = cuisines.includes(c);
              return (
                <button
                  key={c}
                  type="button"
                  onClick={() => toggleItem(cuisines, setCuisines, c)}
                  className={`inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-full text-xs font-semibold border transition ${
                    active
                      ? "bg-saffron-600 text-white border-saffron-600"
                      : "bg-stone-50 text-stone-700 border-stone-200 hover:bg-amber-50"
                  }`}
                >
                  {active && <Check className="w-3.5 h-3.5" />}
                  {c}
                </button>
              );
            })}
          </div>
        </div>

        <div>
          <label className="block text-sm font-bold text-stone-800 mb-2">
            Starter Favourite Dishes (helps cold-start ML)
          </label>
          <div className="flex flex-wrap gap-2">
            {STARTER_DISHES.map((dish) => {
              const active = dishes.includes(dish);
              return (
                <button
                  key={dish}
                  type="button"
                  onClick={() => toggleItem(dishes, setDishes, dish)}
                  className={`px-3 py-1.5 rounded-full text-xs font-medium border transition ${
                    active
                      ? "bg-stone-900 text-amber-300 border-stone-900"
                      : "bg-stone-50 text-stone-700 border-stone-200 hover:bg-stone-100"
                  }`}
                >
                  {dish}
                </button>
              );
            })}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <div className="flex justify-between text-xs font-semibold text-stone-700 mb-1">
              <span>Min Budget</span>
              <span>₹{budgetMin.toLocaleString("en-IN")}</span>
            </div>
            <input
              type="range"
              min={30}
              max={5000}
              step={50}
              value={Math.min(5000, budgetMin)}
              onChange={(e) => setBudgetMin(Number(e.target.value))}
              className="w-full accent-saffron-600"
            />
          </div>
          <div>
            <div className="flex justify-between items-center text-xs font-semibold text-stone-700 mb-1">
              <span>Max Budget (up to ₹20,000+)</span>
              <input
                type="number"
                min={50}
                max={50000}
                step={50}
                value={budgetMax}
                onChange={(e) => setBudgetMax(Math.max(50, Number(e.target.value) || 200))}
                className="w-24 rounded-lg border border-amber-200 bg-amber-50 px-2 py-0.5 text-right font-bold text-saffron-700"
              />
            </div>
            <input
              type="range"
              min={50}
              max={20000}
              step={50}
              value={Math.min(20000, budgetMax)}
              onChange={(e) => setBudgetMax(Number(e.target.value))}
              className="w-full accent-saffron-600"
            />
            <div className="flex flex-wrap gap-1 mt-1.5">
              {[200, 1000, 5000, 10000, 20000].map((amt) => (
                <button
                  key={amt}
                  type="button"
                  onClick={() => setBudgetMax(amt)}
                  className={`px-2 py-0.5 rounded text-[11px] font-semibold border ${
                    budgetMax === amt
                      ? "bg-saffron-600 text-white border-saffron-600"
                      : "bg-stone-50 text-stone-600 border-stone-200"
                  }`}
                >
                  ₹{amt >= 1000 ? `${amt / 1000}K` : amt}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="space-y-2">
          <label className="block text-sm font-bold text-stone-800">Location</label>
          <div className="flex flex-wrap gap-2">
            {Object.entries(CITY_PRESETS).map(([cName, coords]) => (
              <button
                key={cName}
                type="button"
                onClick={() => {
                  setCity(cName);
                  setLat(coords.lat);
                  setLng(coords.lng);
                }}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold border ${
                  city === cName
                    ? "bg-saffron-100 border-saffron-400 text-saffron-900"
                    : "bg-stone-50 border-stone-200 text-stone-700"
                }`}
              >
                {cName}
              </button>
            ))}
            <button
              type="button"
              onClick={detectBrowserLocation}
              className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-semibold bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100"
            >
              <MapPin className="w-3.5 h-3.5" /> Use GPS Location
            </button>
          </div>
          <p className="text-[11px] text-stone-400">
            Active coordinates: {city} ({lat}, {lng})
          </p>
        </div>

        {savedMsg && (
          <div className="rounded-xl bg-emerald-50 border border-emerald-200 px-3.5 py-2.5 text-xs font-semibold text-emerald-800">
            {savedMsg}
          </div>
        )}

        <button
          type="submit"
          className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-saffron-600 hover:bg-saffron-700 text-white font-bold py-3 text-sm transition"
        >
          <Save className="w-4 h-4" /> Save &amp; Update Recommendations
        </button>
      </form>
    </div>
  );
}
