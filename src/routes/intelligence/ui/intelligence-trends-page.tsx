"use client";

import { useEffect, useState } from "react";
import { ArrowUpRight, BarChart3, Building2, Globe, Shield, Zap } from "lucide-react";
import type { IntelligenceTrend } from "../../../entities/intelligence/model/types";
import { loadTrends } from "../../../shared/api/intelligence";
import { Skeleton } from "../../../shared/ui/dashboard";
import { IntelligencePageShell } from "../../../widgets/intelligence-navigation/ui/intelligence-page-shell";

const CATEGORY_COLORS: Record<string, { bg: string; text: string; border: string }> = {
  "Technology infrastructure": { bg: "bg-[#0F1E2A]", text: "text-[#5AABCA]", border: "border-[#1A3A4A]" },
  "Semiconductors": { bg: "bg-[#1A0F2A]", text: "text-[#AA7ACA]", border: "border-[#3A1A4A]" },
  "Cloud infrastructure": { bg: "bg-[#0F2A1A]", text: "text-[#5ACA8A]", border: "border-[#1A4A2A]" },
  "Energy infrastructure": { bg: "bg-[#2A1A0F]", text: "text-[#CA8A5A]", border: "border-[#4A2A1A]" },
  "Energy": { bg: "bg-[#2A1A0F]", text: "text-[#CAAA5A]", border: "border-[#4A3A1A]" },
  "Defense": { bg: "bg-[#1A1A2A]", text: "text-[#8A8ACA]", border: "border-[#2A2A4A]" },
  "Healthcare": { bg: "bg-[#0F2A1A]", text: "text-[#7ACA7A]", border: "border-[#1A4A2A]" },
  "Materials": { bg: "bg-[#2A200F]", text: "text-[#CAA85A]", border: "border-[#4A3A1A]" },
  "Automation": { bg: "bg-[#1A0F0F]", text: "text-[#CA5A5A]", border: "border-[#4A1A1A]" },
  "Technology": { bg: "bg-[#0F1A2A]", text: "text-[#5A8ACA]", border: "border-[#1A2A4A]" },
  "Financials": { bg: "bg-[#0F2A20]", text: "text-[#5ACAAA]", border: "border-[#1A4A3A]" },
  "Communication Services": { bg: "bg-[#1A100F]", text: "text-[#CA7A5A]", border: "border-[#3A2A1A]" },
};

function categoryStyle(category: string) {
  return CATEGORY_COLORS[category] ?? { bg: "bg-[#1A1A1A]", text: "text-[#A09F9A]", border: "border-[#383B3F]" };
}

function BreadthBar({ value, max, label }: { value: number; max: number; label: string }) {
  const pct = Math.min(100, (value / Math.max(max, 1)) * 100);
  return (
    <div className="grid grid-cols-[100px_1fr_28px] items-center gap-2 text-[10px]">
      <span className="text-[#686A6D]">{label}</span>
      <span className="h-1 overflow-hidden rounded-full bg-[#24272A]">
        <i className="block h-full rounded-full bg-[#8F8B80]" style={{ width: `${pct}%` }} />
      </span>
      <b className="text-right font-mono text-[#D7D4CC]">{value}</b>
    </div>
  );
}

export function IntelligenceTrendsPage() {
  const [items, setItems] = useState<IntelligenceTrend[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [retry, setRetry] = useState(0);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    const controller = new AbortController();
    loadTrends(controller.signal)
      .then(setItems)
      .catch((reason: unknown) => {
        if (!controller.signal.aborted)
          setError(reason instanceof Error ? reason.message : "Trends unavailable");
      });
    return () => controller.abort();
  }, [retry]);

  const categories = Array.from(new Set(items?.map((t) => t.category) ?? []));
  const filtered = filter === "all" ? (items ?? []) : (items ?? []).filter((t) => t.category === filter);

  return (
    <IntelligencePageShell active="trends">
      <h1 className="text-3xl font-semibold tracking-[-.035em]">Active trends</h1>
      <p className="mt-2 text-sm text-[#A09F9A]">
        Market-wide trend detection — requires evidence from ≥2 independent companies.
        AI infrastructure, grid, defense, nuclear, copper, robotics and more.
      </p>

      {/* Category filter pills */}
      {items && (
        <div className="mt-4 flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => setFilter("all")}
            className={`rounded-full border px-3 py-1 text-[10px] font-medium transition ${filter === "all" ? "border-[#686A6D] bg-[#282B2F] text-[#D7D4CC]" : "border-[#282B2F] text-[#686A6D] hover:text-[#A09F9A]"}`}
          >
            All ({items.length})
          </button>
          {categories.map((cat) => {
            const style = categoryStyle(cat);
            const count = items.filter((t) => t.category === cat).length;
            return (
              <button
                key={cat}
                type="button"
                onClick={() => setFilter(filter === cat ? "all" : cat)}
                className={`rounded-full border px-3 py-1 text-[10px] font-medium transition ${filter === cat ? `${style.bg} ${style.text} ${style.border}` : "border-[#282B2F] text-[#686A6D] hover:text-[#A09F9A]"}`}
              >
                {cat} ({count})
              </button>
            );
          })}
        </div>
      )}

      {!items && !error ? (
        <div className="mt-7 grid gap-4">
          <Skeleton className="h-56" />
          <Skeleton className="h-56" />
          <Skeleton className="h-56" />
        </div>
      ) : error ? (
        <div className="dashboard-card mt-7 p-6 text-sm text-[#A09F9A]">
          {error}
          <button className="ml-4 rounded border border-[#383B3F] px-3 py-1"
            onClick={() => { setError(null); setRetry((v) => v + 1); }}>
            Retry
          </button>
        </div>
      ) : filtered.length ? (
        <div className="mt-6 grid gap-4">
          {filtered.map((trend) => {
            const style = categoryStyle(trend.category);
            const maxBreadth = Math.max(
              trend.companyCount,
              trend.industriesAffected ?? 0,
              trend.independentSources ?? 0,
            );
            return (
              <article key={trend.id} className="dashboard-card p-5">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-2 mb-2">
                      <span className={`rounded-full border px-2.5 py-0.5 text-[9px] font-semibold ${style.bg} ${style.text} ${style.border}`}>
                        {trend.category}
                      </span>
                      <span className={`rounded-full border px-2 py-0.5 text-[9px] font-semibold ${
                        trend.lifecycleState === "Emerging" ? "bg-[#1E2B38] text-[#86C2F7] border-[#2A3F54]" :
                        trend.lifecycleState === "Accelerating" ? "bg-[#1C2C1D] text-[#84D488] border-[#29422B]" :
                        trend.lifecycleState === "Peaking" ? "bg-[#331D1C] text-[#E07F79] border-[#4A2928]" :
                        "bg-[#252525] text-[#9A9A9A] border-[#383838]"
                      }`}>
                        {trend.lifecycleState}
                      </span>
                      {trend.secConfirmations > 0 && (
                        <span className="rounded-full border border-[#2D4A2D] bg-[#0D1A0D] px-2 py-0.5 text-[9px] text-[#6A9A6A]">
                          {trend.secConfirmations} SEC filings
                        </span>
                      )}
                    </div>
                    <h2 className="text-lg font-medium">{trend.name}</h2>
                    <p className="mt-1.5 max-w-2xl text-xs leading-5 text-[#A09F9A]">{trend.description}</p>
                  </div>
                  <div className="text-right shrink-0">
                    <b className="font-mono text-3xl text-[#B5AA92]">{trend.score.toFixed(0)}</b>
                    <div className="mt-1 text-[9px] text-[#686A6D] space-y-0.5">
                      <div>confidence {trend.confidence.toFixed(0)}%</div>
                      <div className={trend.velocity > 0 ? "text-[#7FA68A]" : "text-[#B77B78]"}>
                        velocity {trend.velocity > 0 ? "+" : ""}{trend.velocity.toFixed(0)}
                      </div>
                      <div className="flex items-center justify-end gap-1 mt-1 pt-1 border-t border-[#252627]">
                        <span>crowding</span>
                        <div className="w-12 h-1.5 bg-[#1F2021] rounded overflow-hidden">
                          <div 
                            className={`h-full ${trend.crowdingScore > 80 ? 'bg-[#E07F79]' : trend.crowdingScore > 40 ? 'bg-[#D6AC63]' : 'bg-[#7FA68A]'}`}
                            style={{ width: `${trend.crowdingScore}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Score history mini chart */}
                {trend.scoreHistory.length > 1 && (
                  <div className="mt-3 flex items-end gap-1 h-8">
                    {trend.scoreHistory.map((point) => (
                      <div key={point.date} className="flex-1 flex flex-col items-center gap-0.5">
                        <div
                          className="w-full rounded-sm bg-[#B5AA92]/30"
                          style={{ height: `${(point.score / 100) * 32}px` }}
                        />
                        <span className="text-[8px] text-[#55575A]">{point.date.slice(5)}</span>
                      </div>
                    ))}
                  </div>
                )}

                <div className="mt-5 grid gap-5 lg:grid-cols-3">
                  {/* Breadth */}
                  <div className="min-w-0">
                    <h3 className="flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D] mb-2">
                      <BarChart3 className="h-3 w-3" /> Trend breadth
                    </h3>
                    <div className="grid gap-1.5">
                      <BreadthBar value={trend.companyCount} max={maxBreadth} label="Companies" />
                      <BreadthBar value={trend.industriesAffected ?? 0} max={maxBreadth} label="Industries" />
                      <BreadthBar value={trend.independentSources ?? 0} max={maxBreadth} label="Ind. sources" />
                      {(trend.secConfirmations ?? 0) > 0 && (
                        <BreadthBar value={trend.secConfirmations} max={maxBreadth} label="SEC confirms" />
                      )}
                    </div>
                  </div>

                  {/* Related companies */}
                  <div className="min-w-0">
                    <h3 className="flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D] mb-2">
                      <Building2 className="h-3 w-3" /> Related companies
                    </h3>
                    <div className="flex flex-wrap gap-1.5">
                      {trend.relatedCompanies.map((ticker) => (
                        <span key={ticker} className="rounded border border-[#303236] bg-[#0F1012] px-2 py-0.5 font-mono text-[10px] text-[#D7D4CC]">
                          {ticker}
                        </span>
                      ))}
                    </div>
                    {trend.factors.length > 0 && (
                      <ul className="mt-2 grid gap-0.5 text-[10px] text-[#686A6D]">
                        {trend.factors.slice(0, 4).map((f) => <li key={f} className="truncate">· {f}</li>)}
                      </ul>
                    )}
                  </div>

                  {/* Supporting news */}
                  <div className="min-w-0">
                    <h3 className="flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D] mb-2">
                      <Globe className="h-3 w-3" /> Supporting news
                    </h3>
                    <div className="grid gap-1.5">
                      {trend.supportingNews.length
                        ? trend.supportingNews.slice(0, 3).map((news, index) =>
                            news.url ? (
                              <a
                                key={`${news.url}-${index}`}
                                href={news.url}
                                target="_blank"
                                rel="noreferrer"
                                className="flex items-start gap-1.5 text-[10px] text-[#A09F9A] hover:text-white leading-4 min-w-0"
                              >
                                <span className="flex-1 truncate">{news.title || news.source || "Source"}</span>
                                <ArrowUpRight className="mt-0.5 h-2.5 w-2.5 shrink-0" />
                              </a>
                            ) : null
                          )
                        : <span className="text-[10px] text-[#686A6D]">Trend supported by filing text; no news link available.</span>
                      }
                    </div>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      ) : (
        <div className="dashboard-card mt-7 p-8 text-center text-sm text-[#686A6D]">
          No active trends were detected. The engine requires evidence from ≥2 independent companies before emitting a trend.
        </div>
      )}
    </IntelligencePageShell>
  );
}
