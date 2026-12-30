"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Compass, Heart, LayoutDashboard, LogOut, Sparkles, User as UserIcon, Utensils } from "lucide-react";
import { useAuth } from "@/context/AuthContext";

const NAV_LINKS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/restaurants", label: "Nearby & Map", icon: Compass },
  { href: "/recommendations", label: "AI & ML Lab", icon: Sparkles },
  { href: "/favorites", label: "Favorites", icon: Heart },
  { href: "/profile", label: "Profile", icon: UserIcon },
];

export function Navbar() {
  const pathname = usePathname();
  const { user, logout, loginDemoUser } = useAuth();

  return (
    <header className="sticky top-0 z-40 border-b border-amber-200/70 bg-white/90 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <Link href="/" className="flex items-center gap-2.5 shrink-0">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-saffron-500 to-orange-600 text-white flex items-center justify-center shadow-sm">
            <Utensils className="w-5 h-5" />
          </div>
          <div>
            <span className="font-extrabold text-lg tracking-tight text-stone-900">FoodWise</span>
            <span className="hidden sm:inline-block ml-2 text-[10px] font-semibold uppercase tracking-wider bg-amber-100 text-saffron-800 px-2 py-0.5 rounded-full">
              Free AI Engine
            </span>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-1">
          {NAV_LINKS.map((link) => {
            const Icon = link.icon;
            const active = pathname === link.href;
            return (
              <Link
                key={link.href}
                href={link.href}
                className={`inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-sm font-medium transition ${
                  active
                    ? "bg-saffron-50 text-saffron-800 font-semibold"
                    : "text-stone-600 hover:bg-stone-100 hover:text-stone-900"
                }`}
              >
                <Icon className="w-4 h-4" />
                {link.label}
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          {user ? (
            <>
              <Link
                href="/preferences"
                className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-amber-50 border border-amber-200 text-xs font-semibold text-saffron-900 hover:bg-amber-100 transition"
              >
                <span>{user.name.split(" ")[0]}</span>
                <span className="text-stone-400">·</span>
                <span>{user.dietary_type}</span>
                <span className="text-stone-400">·</span>
                <span>₹{user.budget.toLocaleString("en-IN")}</span>
              </Link>
              <button
                type="button"
                onClick={logout}
                className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl border border-stone-200 text-xs font-medium text-stone-600 hover:bg-stone-100"
              >
                <LogOut className="w-3.5 h-3.5" />
                <span className="hidden sm:inline">Logout</span>
              </button>
            </>
          ) : (
            <>
              <button
                type="button"
                onClick={() => loginDemoUser()}
                className="hidden sm:inline-flex px-3 py-1.5 rounded-xl bg-amber-100 text-saffron-900 text-xs font-semibold hover:bg-amber-200 transition"
              >
                Demo: Kurnool Veg
              </button>
              <Link
                href="/login"
                className="px-3 py-1.5 rounded-xl text-sm font-medium text-stone-700 hover:bg-stone-100"
              >
                Login
              </Link>
              <Link
                href="/register"
                className="px-3.5 py-1.5 rounded-xl bg-saffron-600 text-white text-sm font-semibold hover:bg-saffron-700 transition shadow-sm"
              >
                Sign Up
              </Link>
            </>
          )}
        </div>
      </div>

      <div className="md:hidden flex items-center gap-1 px-3 pb-2 overflow-x-auto">
        {NAV_LINKS.map((link) => {
          const active = pathname === link.href;
          return (
            <Link
              key={link.href}
              href={link.href}
              className={`px-3 py-1 rounded-lg text-xs font-medium whitespace-nowrap ${
                active ? "bg-saffron-600 text-white" : "bg-stone-100 text-stone-700"
              }`}
            >
              {link.label}
            </Link>
          );
        })}
      </div>
    </header>
  );
}
