"use client";

import React, { useEffect, useState } from "react";
import { BarChart3, Bot, CheckCircle2, Cpu, LocateFixed, Send, Sparkles } from "lucide-react";
import { AiAnalysis, apiFetch, PossibilitiesPayload, RecommendationItem } from "@/services/api";
import { useAuth } from "@/context/AuthContext";
import { AIAnalysisSpotlight } from "@/components/AIAnalysisSpotlight";
import { FoodCard } from "@/components/FoodCard";
import { PossibilitiesExplorer } from "@/components/PossibilitiesExplorer";

interface EvalMetrics {
  k: number;
  dataset_stats: Record<string, number>;
  models: Record<
    string,
    {
      "precision@5": number;
      "recall@5": number;
      "ndcg@5": number;
      rmse: number;
      mae: number;
    }
  >;
}

interface ProviderInfo {
  id: string;
  name: string;
  cost: string;
  active: boolean;
  model: string;
}

const SAMPLE_QUERIES = [
  "Suggest vegetarian food under ₹150 near me",
  "Spicy non-veg dishes under ₹250 near me",
  "Group feast or catering under ₹10,000 near me",
  "Grand party platter under ₹20,000",
  "Healthy vegan salad or bowl under ₹200",
];

export default function RecommendationsLabPage() {
  const { user } = useAuth();
  const activeUserId = user?.user_id || 1;

  const [query, setQuery] = useState("Suggest vegetarian food under ₹150 near me");
  const [assistantReply, setAssistantReply] = useState("");
  const [assistantAnalysis, setAssistantAnalysis] = useState<AiAnalysis | null>(null);
  const [assistantPossibilities, setAssistantPossibilities] = useState<PossibilitiesPayload | null>(null);
  const [assistantItems, setAssistantItems] = useState<RecommendationItem[]>([]);
  const [gpsCoords, setGpsCoords] = useState<{ lat: number; lng: number } | null>(null);

  const [providers, setProviders] = useState<ProviderInfo[]>([]);
  const [activePrimaryAi, setActivePrimaryAi] = useState("");

  const [algorithm, setAlgorithm] = useState<"hybrid" | "semantic" | "ml_60_40" | "content" | "collaborative">("hybrid");
  const [algoItems, setAlgoItems] = useState<RecommendationItem[]>([]);
  const [metrics, setMetrics] = useState<EvalMetrics | null>(null);

  useEffect(() => {
    apiFetch<EvalMetrics>("/recommendations/metrics/evaluation")
      .then(setMetrics)
      .catch(() => {});
    apiFetch<{ active_primary_ai: string; providers: ProviderInfo[] }>("/recommendations/ai/providers")
      .then((res) => {
        setActivePrimaryAi(res.active_primary_ai);
        setProviders(res.providers);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    apiFetch<{ recommendations: RecommendationItem[] }>(
      `/recommendations/${activeUserId}?algorithm=${algorithm}&top_k=8`
    )
      .then((res) => setAlgoItems(res.recommendations))
      .catch(() => {});
  }, [activeUserId, algorithm]);

  const askAssistant = async (text: string, coordsOverride?: { lat: number; lng: number }) => {
    const activeCoords = coordsOverride || gpsCoords;
    const res = await apiFetch<{
      assistant_message: string;
      ai_analysis?: AiAnalysis | null;
      possibilities?: PossibilitiesPayload | null;
      recommendations: RecommendationItem[];
    }>("/recommendations/assistant", {
      method: "POST",
      body: JSON.stringify({
        query: text,
        user_id: activeUserId,
        latitude: activeCoords?.lat ?? user?.latitude ?? 15.8281,
        longitude: activeCoords?.lng ?? user?.longitude ?? 78.0373,
        use_llm: true,
      }),
    });
    setAssistantReply(res.assistant_message);
    setAssistantAnalysis(res.ai_analysis || null);
    setAssistantPossibilities(res.possibilities || null);
    setAssistantItems(res.recommendations);
  };

  const handleUseGps = () => {
    if (!navigator.geolocation) return;
    navigator.geolocation.getCurrentPosition((pos) => {
      const coords = {
        lat: Number(pos.coords.latitude.toFixed(6)),
        lng: Number(pos.coords.longitude.toFixed(6)),
      };
      setGpsCoords(coords);
      askAssistant(query, coords);
    });
  };

  useEffect(() => {
    askAssistant(query).catch(() => {});
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) askAssistant(query.trim());
  };

  return (
    <div className="space-y-10">
      <div>
        <h1 className="text-2xl sm:text-3xl font-extrabold text-stone-900 flex items-center gap-2">
          <Sparkles className="w-6 h-6 text-saffron-600" /> Free AI Lab &amp; Combinatorial Analyzer
        </h1>
        <p className="text-xs text-stone-500 mt-1">
          Powered by local free Semantic AI (TruncatedSVD + Ridge + TF-IDF + KNN) plus optional Ollama, Hugging Face, Groq, and Gemini free tiers.
        </p>
      </div>

      {/* Free AI Models Status */}
      {providers.length > 0 && (
        <section className="rounded-3xl border border-amber-200 bg-white p-5 shadow-sm space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2 font-bold text-sm text-stone-900">
              <Cpu className="w-4 h-4 text-saffron-600" /> Active Free AI Models
            </div>
            <span className="rounded-full bg-emerald-100 text-emerald-800 px-3 py-0.5 text-xs font-bold">
              Primary: {activePrimaryAi}
            </span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2.5">
            {providers.map((p) => (
              <div
                key={p.id}
                className={`rounded-2xl border p-3 text-xs space-y-1 ${
                  p.active ? "border-emerald-300 bg-emerald-50/60" : "border-stone-200 bg-stone-50"
                }`}
              >
                <div className="font-bold text-stone-900 flex items-center gap-1">
                  <CheckCircle2
                    className={`w-3.5 h-3.5 shrink-0 ${p.active ? "text-emerald-600" : "text-stone-300"}`}
                  />
                  <span className="truncate">{p.name}</span>
                </div>
                <div className="text-[11px] text-stone-600">{p.cost}</div>
                <div className="text-[10px] font-mono text-stone-500 truncate">{p.model}</div>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* AI Food Assistant */}
      <section className="rounded-3xl border border-amber-200 bg-white p-6 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <Bot className="w-5 h-5 text-saffron-600" />
            <h2 className="text-lg font-bold text-stone-900">AI Food Assistant</h2>
          </div>
          <button
            type="button"
            onClick={handleUseGps}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold transition ${
              gpsCoords
                ? "bg-blue-600 text-white"
                : "bg-blue-50 text-blue-700 border border-blue-200 hover:bg-blue-100"
            }`}
          >
            <LocateFixed className="w-3.5 h-3.5" />
            {gpsCoords ? `GPS (${gpsCoords.lat.toFixed(2)}, ${gpsCoords.lng.toFixed(2)})` : "Use Current Location"}
          </button>
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col sm:flex-row gap-2">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask e.g. 'Suggest vegetarian food under ₹150 near me'"
            className="flex-1 rounded-xl border border-stone-200 bg-stone-50 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-saffron-500"
          />
          <button
            type="submit"
            className="inline-flex items-center justify-center gap-1.5 px-5 py-2.5 rounded-xl bg-saffron-600 hover:bg-saffron-700 text-white text-sm font-bold transition"
          >
            <Send className="w-4 h-4" /> Ask AI
          </button>
        </form>

        <div className="flex flex-wrap gap-2">
          {SAMPLE_QUERIES.map((sq) => (
            <button
              key={sq}
              type="button"
              onClick={() => {
                setQuery(sq);
                askAssistant(sq);
              }}
              className="text-xs px-3 py-1 rounded-full bg-amber-50 border border-amber-200 text-saffron-900 hover:bg-amber-100 transition"
            >
              {sq}
            </button>
          ))}
        </div>

        {assistantReply && (
          <div className="rounded-xl bg-stone-900 text-amber-200 px-4 py-2.5 text-xs font-medium">
            {assistantReply}
          </div>
        )}

        <AIAnalysisSpotlight analysis={assistantAnalysis} />

        <PossibilitiesExplorer possibilities={assistantPossibilities} />

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {assistantItems.map((item) => (
            <FoodCard key={item.food_id} item={item} />
          ))}
        </div>
      </section>

      {/* Algorithm Comparison Explorer */}
      <section className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <h2 className="text-xl font-bold text-stone-900">Compare AI &amp; ML Algorithms</h2>
            <p className="text-xs text-stone-500">
              See how different AI weighting strategies rank dishes for User #{activeUserId}
            </p>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {[
              { id: "hybrid", label: "Full Hybrid AI" },
              { id: "semantic", label: "Semantic SVD+Ridge AI" },
              { id: "ml_60_40", label: "ML 60/40 (TF-IDF + KNN)" },
              { id: "content", label: "Content-Based (TF-IDF)" },
              { id: "collaborative", label: "Collaborative (KNN)" },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setAlgorithm(tab.id as typeof algorithm)}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold border transition ${
                  algorithm === tab.id
                    ? "bg-saffron-600 text-white border-saffron-600"
                    : "bg-white text-stone-700 border-stone-200 hover:bg-amber-50"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {algoItems.map((item) => (
            <FoodCard key={item.food_id} item={item} />
          ))}
        </div>
      </section>

      {metrics && (
        <section className="rounded-3xl border border-stone-200 bg-white p-6 shadow-sm space-y-4">
          <div className="flex items-center gap-2">
            <BarChart3 className="w-5 h-5 text-saffron-600" />
            <div>
              <h2 className="text-lg font-bold text-stone-900">ML Evaluation Benchmark (Chronological Holdout Split)</h2>
              <p className="text-xs text-stone-500">
                Dataset: {metrics.dataset_stats.restaurants} restaurants · {metrics.dataset_stats.food_items} dishes · {metrics.dataset_stats.users} users · {metrics.dataset_stats.total_ratings} ratings ({metrics.dataset_stats.train_ratings} train / {metrics.dataset_stats.test_ratings} test)
              </p>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm border-collapse">
              <thead>
                <tr className="border-b border-stone-200 text-xs uppercase text-stone-500">
                  <th className="py-2.5 px-3">Model</th>
                  <th className="py-2.5 px-3">Precision@5</th>
                  <th className="py-2.5 px-3">Recall@5</th>
                  <th className="py-2.5 px-3">NDCG@5</th>
                  <th className="py-2.5 px-3">RMSE (lower better)</th>
                  <th className="py-2.5 px-3">MAE (lower better)</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(metrics.models).map(([name, m]) => (
                  <tr key={name} className="border-b border-stone-100 last:border-0">
                    <td className="py-3 px-3 font-bold capitalize text-stone-900">
                      {name.replace("_", "-")}
                    </td>
                    <td className="py-3 px-3">{m["precision@5"]}</td>
                    <td className="py-3 px-3">{m["recall@5"]}</td>
                    <td className="py-3 px-3">{m["ndcg@5"]}</td>
                    <td className="py-3 px-3 font-semibold text-saffron-700">{m.rmse}</td>
                    <td className="py-3 px-3">{m.mae}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}
