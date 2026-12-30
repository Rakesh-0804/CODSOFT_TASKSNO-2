"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Brain, CheckCircle2, Cpu, MapPin, Sparkles, Tag, Trophy } from "lucide-react";
import { AiAnalysis } from "@/services/api";

export function AIAnalysisSpotlight({ analysis }: { analysis: AiAnalysis | null }) {
  if (!analysis) return null;

  return (
    <section className="rounded-3xl border-2 border-amber-400/70 bg-gradient-to-br from-stone-950 via-stone-900 to-saffron-950 text-white p-5 sm:p-7 shadow-xl space-y-5">
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-start gap-3.5">
          <div className="w-11 h-11 rounded-2xl bg-amber-400 text-stone-950 flex items-center justify-center shrink-0 shadow-md">
            <Brain className="w-6 h-6" />
          </div>
          <div className="space-y-1.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1.5 text-[11px] font-extrabold uppercase tracking-wider text-amber-300">
                <Cpu className="w-3.5 h-3.5" /> Live Free AI Engine Spotlight
              </span>
              {analysis.ai_model_used && (
                <span className="rounded-full bg-emerald-500/20 border border-emerald-400/40 px-2.5 py-0.5 text-[10px] font-bold text-emerald-300">
                  Active Model: {analysis.ai_model_used}
                </span>
              )}
            </div>
            <p className="text-sm sm:text-base text-stone-100 font-medium leading-relaxed">
              {analysis.summary}
            </p>
            {analysis.extracted_taste_keywords && analysis.extracted_taste_keywords.length > 0 && (
              <div className="flex flex-wrap items-center gap-1.5 pt-0.5">
                <span className="inline-flex items-center gap-1 text-[10px] font-bold text-stone-400 uppercase">
                  <Tag className="w-3 h-3" /> Detected Taste Signals:
                </span>
                {analysis.extracted_taste_keywords.slice(0, 6).map((kw) => (
                  <span
                    key={kw}
                    className="rounded-md bg-white/10 px-2 py-0.5 text-[10px] font-semibold text-amber-200"
                  >
                    {kw}
                  </span>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="grid grid-cols-4 gap-2 shrink-0 text-center">
          <div className="rounded-2xl bg-white/10 border border-white/10 px-3 py-2">
            <div className="text-base font-extrabold text-amber-300">
              {analysis.total_catalog_dishes ?? 744}
            </div>
            <div className="text-[10px] text-stone-300">Scanned</div>
          </div>
          <div className="rounded-2xl bg-white/10 border border-white/10 px-3 py-2">
            <div className="text-base font-extrabold text-amber-300">{analysis.total_matches}</div>
            <div className="text-[10px] text-stone-300">Matched</div>
          </div>
          <div className="rounded-2xl bg-white/10 border border-white/10 px-3 py-2">
            <div className="text-base font-extrabold text-emerald-300">
              {analysis.avg_match_percent}%
            </div>
            <div className="text-[10px] text-stone-300">Avg Score</div>
          </div>
          <div className="rounded-2xl bg-white/10 border border-white/10 px-3 py-2">
            <div className="text-base font-extrabold text-sky-300">
              {analysis.nearest_km !== null ? `${analysis.nearest_km} km` : `${analysis.unique_outlets}`}
            </div>
            <div className="text-[10px] text-stone-300">
              {analysis.nearest_km !== null ? "Nearest" : "Outlets"}
            </div>
          </div>
        </div>
      </div>

      {analysis.pipeline_steps && analysis.pipeline_steps.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {analysis.pipeline_steps.map((step) => (
            <div
              key={step.stage}
              className="rounded-2xl bg-white/5 border border-white/10 p-3.5 space-y-1.5"
            >
              <div className="text-xs font-extrabold text-amber-300 flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                <span>{step.stage}</span>
              </div>
              <div className="text-xs font-semibold text-white">{step.what_ai_did}</div>
              <div className="text-[11px] text-stone-300 leading-snug">{step.how_analyzed}</div>
              <div className="pt-1 text-[11px] font-bold text-emerald-300">→ {step.output}</div>
            </div>
          ))}
        </div>
      )}

      {analysis.top_pick && (
        <div className="rounded-2xl bg-gradient-to-r from-amber-400/20 via-saffron-500/20 to-amber-300/10 border border-amber-300/40 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-start gap-3">
            <div className="w-9 h-9 rounded-xl bg-amber-300 text-stone-950 flex items-center justify-center shrink-0">
              <Trophy className="w-5 h-5" />
            </div>
            <div>
              <div className="text-[11px] font-extrabold uppercase tracking-wider text-amber-300 flex items-center gap-1">
                <Sparkles className="w-3 h-3" /> What AI Recommends #1 For You
              </div>
              <div className="text-base font-extrabold text-white mt-0.5">
                {analysis.top_pick.food_name}{" "}
                <span className="text-amber-200 font-semibold text-sm">
                  at {analysis.top_pick.restaurant} · ₹{analysis.top_pick.price.toLocaleString("en-IN")}
                </span>
              </div>
              <div className="text-xs text-stone-200 flex flex-wrap items-center gap-2 mt-0.5">
                <span>{analysis.top_pick.reason}</span>
                {analysis.top_pick.distance_km !== null && (
                  <span className="inline-flex items-center gap-1 text-sky-300 font-semibold">
                    <MapPin className="w-3 h-3" /> {analysis.top_pick.distance_km} km away
                  </span>
                )}
              </div>
            </div>
          </div>

          <Link
            href={`/food/${analysis.top_pick.food_id}`}
            className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-amber-300 hover:bg-amber-200 text-stone-950 px-4 py-2 text-xs font-extrabold transition shrink-0"
          >
            {analysis.top_pick.match_percent}% Match · View Dish <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>
      )}
    </section>
  );
}
