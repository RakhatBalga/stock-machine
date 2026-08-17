"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Activity, Cpu, Layers3, Search, Sparkles, TrendingUp, Zap } from "lucide-react";
import type { IntelligenceOverview } from "../../../entities/intelligence/model/types";
import { loadIntelligenceOverview } from "../../../shared/api/intelligence";
import { Skeleton } from "../../../shared/ui/dashboard";
import { IntelligencePageShell } from "../../../widgets/intelligence-navigation/ui/intelligence-page-shell";

type StatCardProps = { label: string; value: number | string | null; icon: React.ReactNode; accent?: boolean };

function StatCard({ label, value, icon, accent }: StatCardProps) {
  return (
    <div className={`rounded-xl border p-4 ${accent ? "border-[#4A6A52] bg-[#0E1A10]" : "border-[#282B2F] bg-[#11131A]"}`}>
      <div className="flex items-center justify-between mb-2">
        <span className="text-[10px] uppercase tracking-wider text-[#686A6D]">{label}</span>
        <span className={accent ? "text-[#7FA68A]" : "text-[#686A6D]"}>{icon}</span>
      </div>
      <strong className="block font-mono text-2xl text-[#D7D4CC]">{value ?? "—"}</strong>
    </div>
  );
}

export function IntelligenceOverviewPage() {
  const [data, setData] = useState<IntelligenceOverview | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [retry, setRetry] = useState(0);

  useEffect(() => {
    const controller = new AbortController();
    loadIntelligenceOverview(controller.signal)
      .then(setData)
      .catch((reason: unknown) => {
        if (!controller.signal.aborted)
          setError(reason instanceof Error ? reason.message : "Overview unavailable");
      });
    return () => controller.abort();
  }, [retry]);

  return (
    <IntelligencePageShell active="overview">
      <h1 className="text-3xl font-semibold tracking-[-.035em]">Intelligence overview</h1>
      <p className="mt-2 text-sm text-[#A09F9A]">
        Market discovery engine — scanning {data?.companiesScanned ?? "…"} companies across all sectors.
      </p>

      {!data && !error ? (
        <div className="mt-7 grid gap-4 md:grid-cols-3">
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
          <Skeleton className="h-28" />
        </div>
      ) : error ? (
        <div className="dashboard-card mt-7 p-6 text-sm text-[#A09F9A]">
          {error}
          <button
            className="ml-4 rounded border border-[#383B3F] px-3 py-1"
            onClick={() => { setError(null); setRetry((v) => v + 1); }}
          >
            Retry
          </button>
        </div>
      ) : data && (
        <>
          {/* ── Discovery Engine Stats ── */}
          <div className="mt-7">
            <h2 className="mb-3 flex items-center gap-2 text-xs uppercase tracking-wider text-[#686A6D]">
              <Search className="h-3 w-3" /> Market scan summary
            </h2>
            <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
              <StatCard label="Companies scanned" value={data.companiesScanned} icon={<Cpu className="h-3.5 w-3.5" />} />
              <StatCard label="Candidates" value={data.candidates} icon={<Layers3 className="h-3.5 w-3.5" />} />
              <StatCard label="Deep analyses" value={data.deepAnalyses} icon={<Activity className="h-3.5 w-3.5" />} />
              <StatCard label="Opportunities" value={data.opportunities} icon={<TrendingUp className="h-3.5 w-3.5" />} />
              <StatCard label="New discoveries" value={data.newDiscoveries} icon={<Sparkles className="h-3.5 w-3.5" />} accent />
              <StatCard label="Active trends" value={data.activeTrends} icon={<Zap className="h-3.5 w-3.5" />} />
            </div>
          </div>

          {/* ── Opportunity / Trend counts ── */}
          <div className="mt-5 grid gap-4 md:grid-cols-3">
            {[
              ["Active opportunities", data.activeOpportunities],
              ["Active trends", data.activeTrends],
              ["Highest score", data.highestIntelligenceScore ?? "—"],
            ].map(([label, value]) => (
              <div key={String(label)} className="dashboard-card p-5">
                <span className="text-[10px] uppercase tracking-wide text-[#686A6D]">{label}</span>
                <strong className="mt-3 block font-mono text-3xl text-[#D7D4CC]">{value}</strong>
              </div>
            ))}
          </div>

          {/* ── Top opportunities + trends ── */}
          <div className="mt-5 grid gap-5 xl:grid-cols-2">
            <div className="dashboard-card p-5">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-medium">Top opportunities</h2>
                <Link href="/intelligence/opportunities" className="text-xs text-[#A09F9A]">Open feed →</Link>
              </div>
              <div className="mt-4 grid gap-2">
                {data.topOpportunities.map((item) => (
                  <div
                    key={`${item.ticker}-${item.trend.id}`}
                    className="grid grid-cols-[60px_1fr_60px_48px] gap-3 border-t border-[#282B2F] py-3 text-xs"
                  >
                    <b>{item.ticker}</b>
                    <span className="text-[#A09F9A] truncate">{item.trend.name}</span>
                    {item.isNewDiscovery ? (
                      <span className="self-center rounded-full bg-[#2B1F0E] border border-[#6A4A1F] px-1.5 py-0.5 text-[9px] font-semibold text-[#C9871A]">
                        NEW
                      </span>
                    ) : (
                      <span className="self-center text-[9px] text-[#686A6D]">
                        {item.portfolioStatus === "owned" ? "Owned" : ""}
                      </span>
                    )}
                    <b className="text-right font-mono text-[#B5AA92]">
                      {item.intelligenceScore.total.toFixed(0)}
                    </b>
                  </div>
                ))}
              </div>
            </div>

            <div className="dashboard-card p-5">
              <div className="flex items-center justify-between">
                <h2 className="text-sm font-medium">Active trends</h2>
                <Link href="/intelligence/trends" className="text-xs text-[#A09F9A]">Explore →</Link>
              </div>
              <div className="mt-4 grid gap-2">
                {data.topTrends.map((item) => (
                  <div key={item.id} className="grid grid-cols-[1fr_80px_48px] gap-3 border-t border-[#282B2F] py-3 text-xs">
                    <span>
                      {item.name}
                      <small className="mt-1 block text-[#686A6D]">{item.category}</small>
                    </span>
                    <small className="self-center text-[#686A6D]">
                      {item.companyCount} co · {item.industriesAffected ?? 0} sectors
                    </small>
                    <b className="text-right font-mono text-[#B5AA92]">{item.score.toFixed(0)}</b>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* ── Beneficiary distribution ── */}
          <div className="dashboard-card mt-5 p-5">
            <h2 className="text-sm font-medium">Beneficiary distribution</h2>
            <div className="mt-4 grid grid-cols-3 gap-3 text-center">
              {[
                ["Direct", data.beneficiaryDistribution.direct],
                ["Second-order", data.beneficiaryDistribution.secondOrder],
                ["Third-order", data.beneficiaryDistribution.thirdOrder],
              ].map(([label, value]) => (
                <div key={String(label)} className="rounded-lg border border-[#282B2F] p-4">
                  <b className="block font-mono text-xl">{value}</b>
                  <span className="text-[10px] text-[#686A6D]">{label}</span>
                </div>
              ))}
            </div>
          </div>
        </>
      )}
    </IntelligencePageShell>
  );
}
