"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { apiFetch, User } from "@/services/api";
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

const CITY_COORDS: Record<string, { lat: number; lng: number }> = {
  Kurnool: { lat: 15.8281, lng: 78.0373 },
  Hyderabad: { lat: 17.385, lng: 78.4867 },
  Vijayawada: { lat: 16.5062, lng: 80.648 },
  Tirupati: { lat: 13.6288, lng: 79.4192 },
  Bengaluru: { lat: 12.9716, lng: 77.5946 },
};

export default function RegisterPage() {
  const router = useRouter();
  const { loginWithToken } = useAuth();
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [dietaryType, setDietaryType] = useState("Veg");
  const [budget, setBudget] = useState(500);
  const [city, setCity] = useState("Kurnool");
  const [selectedCuisines, setSelectedCuisines] = useState<string[]>(["South Indian"]);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const toggleCuisine = (c: string) => {
    setSelectedCuisines((prev) =>
      prev.includes(c) ? prev.filter((x) => x !== c) : [...prev, c]
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const coords = CITY_COORDS[city] || CITY_COORDS.Kurnool;
      const res = await apiFetch<{ access_token: string; user: User }>("/auth/register", {
        method: "POST",
        body: JSON.stringify({
          name,
          email,
          password,
          budget,
          dietary_type: dietaryType,
          favourite_cuisine: selectedCuisines.join(", ") || "South Indian",
          location: city,
          latitude: coords.lat,
          longitude: coords.lng,
        }),
      });
      loginWithToken(res.access_token, res.user);
      router.push("/preferences");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="max-w-lg mx-auto py-6">
      <div className="rounded-3xl border border-amber-200 bg-white p-6 sm:p-8 shadow-sm space-y-5">
        <div>
          <h1 className="text-2xl font-extrabold text-stone-900">Join FoodWise</h1>
          <p className="text-xs text-stone-500 mt-1">
            Tell us your taste preferences so our AI engine can tailor recommendations and meal combos.
          </p>
        </div>

        {error && (
          <div className="rounded-xl bg-rose-50 border border-rose-200 px-3 py-2 text-xs text-rose-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">Full Name</label>
              <input
                type="text"
                required
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Karthik Rao"
                className="w-full rounded-xl border border-stone-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">Email</label>
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="karthik@example.com"
                className="w-full rounded-xl border border-stone-200 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">Password</label>
              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Min 6 characters"
                className="w-full rounded-xl border border-stone-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">City</label>
              <select
                value={city}
                onChange={(e) => setCity(e.target.value)}
                className="w-full rounded-xl border border-stone-200 px-3 py-2 text-sm bg-white"
              >
                {Object.keys(CITY_COORDS).map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-stone-700 mb-1">
                Dietary Preference
              </label>
              <select
                value={dietaryType}
                onChange={(e) => setDietaryType(e.target.value)}
                className="w-full rounded-xl border border-stone-200 px-3 py-2 text-sm bg-white"
              >
                <option value="Veg">Vegetarian</option>
                <option value="Vegan">Vegan</option>
                <option value="Non-Veg">Non-Vegetarian</option>
              </select>
            </div>
            <div>
              <div className="flex justify-between items-center text-xs font-semibold text-stone-700 mb-1">
                <span>Preferred Budget (up to ₹20K)</span>
                <input
                  type="number"
                  min={50}
                  max={50000}
                  step={50}
                  value={budget}
                  onChange={(e) => setBudget(Math.max(50, Number(e.target.value) || 200))}
                  className="w-20 rounded-lg border border-amber-200 bg-amber-50 px-2 py-0.5 text-right font-bold text-saffron-700"
                />
              </div>
              <input
                type="range"
                min={50}
                max={20000}
                step={50}
                value={Math.min(20000, budget)}
                onChange={(e) => setBudget(Number(e.target.value))}
                className="w-full accent-saffron-600 mt-1"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-stone-700 mb-1.5">
              Favourite Cuisines
            </label>
            <div className="flex flex-wrap gap-1.5">
              {CUISINES.map((c) => {
                const active = selectedCuisines.includes(c);
                return (
                  <button
                    key={c}
                    type="button"
                    onClick={() => toggleCuisine(c)}
                    className={`px-3 py-1 rounded-full text-xs font-medium border transition ${
                      active
                        ? "bg-saffron-600 text-white border-saffron-600"
                        : "bg-stone-50 text-stone-700 border-stone-200 hover:bg-amber-50"
                    }`}
                  >
                    {c}
                  </button>
                );
              })}
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-xl bg-saffron-600 hover:bg-saffron-700 text-white font-bold py-2.5 text-sm transition"
          >
            {submitting ? "Creating account..." : "Create Account & Setup Preferences"}
          </button>
        </form>

        <p className="text-center text-xs text-stone-500">
          Already registered?{" "}
          <Link href="/login" className="font-semibold text-saffron-700 hover:underline">
            Login here
          </Link>
        </p>
      </div>
    </div>
  );
}
