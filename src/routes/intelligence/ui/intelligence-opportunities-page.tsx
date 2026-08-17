"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import {
  ArrowLeft,
  ArrowUp,
  ArrowDown,
  ArrowRight,
  ArrowUpRight,
  CheckCircle2,
  ChevronRight,
  Database,
  Gauge,
  Layers3,
  ShieldAlert,
  Sparkles,
  TrendingUp,
  Zap,
} from "lucide-react";
import type {
  BeneficiaryExposure,
  DiscoveryChain,
  EvidenceKind,
  IntelligenceOpportunity,
  OpportunitiesResponse,
} from "../../../entities/intelligence/model/types";
import { LanguageSwitcher } from "../../../features/language-switcher/ui/language-switcher";
import { loadOpportunities } from "../../../shared/api/intelligence";
import { intelligenceDictionaries } from "../../../shared/config/intelligence-i18n";
import type { Language } from "../../../shared/config/i18n";
import { money } from "../../../shared/lib/format";
import { cn } from "../../../shared/lib/cn";
import { Skeleton } from "../../../shared/ui/dashboard";

const levelLabels = {
  direct: "direct",
  second_order: "secondOrder",
  third_order: "thirdOrder",
} as const;

const evidenceLabels: Record<EvidenceKind, "fact" | "modelInference" | "calculatedMetric"> = {
  fact: "fact",
  model_inference: "modelInference",
  calculated_metric: "calculatedMetric",
};

type Tab = "all" | "discoveries" | "emerging";

function ManagementSignalsBlock({ commentary, score }: {
  commentary: Exclude<IntelligenceOpportunity["managementCommentary"], null>;
  score: number;
}) {
  const getSignalIcon = (val: string) => {
    const v = val.toLowerCase();
    if (v === "accelerating" || v === "improving" || v === "increasing" || v === "raised") {
      return <ArrowUp className="h-3 w-3 text-[#6DB87D]" />;
    }
    if (v === "weakening" || v === "decreasing" || v === "lowered") {
      return <ArrowDown className="h-3 w-3 text-[#D65F5F]" />;
    }
    if (v === "stable" || v === "maintained") {
      return <ArrowRight className="h-3 w-3 text-[#A09F9A]" />;
    }
    return <span className="text-[#686A6D] text-[10px]">?</span>;
  };

  const fields = [
    { label: "Demand", data: commentary.demand },
    { label: "Guidance", data: commentary.guidance },
    { label: "Margin", data: commentary.margin_outlook || (commentary as any).marginOutlook },
    { label: "Capex", data: commentary.capex },
  ];

  return (
    <div className="flex flex-wrap items-center gap-3">
      <div className="flex flex-wrap gap-2">
        {fields.map(f => {
          if (!f.data) return null;
          const val = typeof f.data === "string" ? f.data : f.data.value;
          const evidence = typeof f.data === "object" ? f.data.evidence : undefined;
          return (
            <div key={f.label} className="flex cursor-help items-center gap-1 rounded border border-[#282B2F] bg-[#17181A] px-2 py-0.5 text-[10px] text-[#D7D4CC]" title={evidence || val}>
              <span className="text-[#A09F9A] uppercase tracking-wide">{f.label}</span> {getSignalIcon(val)}
            </div>
          );
        })}
      </div>
      <div className="ml-auto flex items-center gap-1.5 text-[10px]">
        <span className="text-[#686A6D] uppercase tracking-wide">Change Score</span>
        <span className={cn("font-mono text-xs", score >= 60 ? "text-[#6DB87D]" : score <= 40 ? "text-[#D65F5F]" : "text-[#D7D4CC]")}>{score.toFixed(0)}</span>
      </div>
    </div>
  );
}

function DiscoveryChainBadge({ chain }: { chain: DiscoveryChain }) {
  if (!chain) return null;
  return (
    <div className="mt-3 rounded-lg border border-[#2B2200] bg-[#1A1500] px-3 py-2">
      <p className="mb-1.5 text-[9px] uppercase tracking-wider text-[#7B6A30]">Why FinScope found this</p>
      <div className="flex flex-wrap items-center gap-1">
        {chain.steps.map((step, i) => (
          <span key={`${step.label}-${i}`} className="flex items-center gap-1">
            <span className={cn(
              "rounded px-1.5 py-0.5 text-[10px] font-medium",
              step.kind === "trend" && "bg-[#1E2A1E] text-[#7FA68A]",
              step.kind === "industry" && "bg-[#1E1E2A] text-[#8A8ACA]",
              step.kind === "product" && "bg-[#2A1E1E] text-[#CA8A7F]",
              step.kind === "company" && "bg-[#282B2F] text-[#D7D4CC] font-bold",
            )}>
              {step.label}
            </span>
            {i < chain.steps.length - 1 && (
              <ChevronRight className="h-2.5 w-2.5 text-[#55575A]" />
            )}
          </span>
        ))}
      </div>
    </div>
  );
}

function ScoreVelocityBadge({ velocity }: { velocity: number }) {
  if (Math.abs(velocity) < 1) return null;
  const up = velocity > 0;
  return (
    <span className={cn(
      "inline-flex items-center gap-0.5 rounded-full px-2 py-0.5 text-[9px] font-semibold",
      up ? "bg-[#0F2013] border border-[#2D5035] text-[#6DB87D]" : "bg-[#1F0D0D] border border-[#4A2020] text-[#B77B78]",
    )}>
      {up ? "↑" : "↓"} {Math.abs(velocity).toFixed(0)} / 7d
    </span>
  );
}

function PortfolioStatusBadge({ status }: { status: string }) {
  if (status === "owned") return (
    <span className="rounded border border-[#303236] px-2 py-0.5 text-[9px] text-[#7FA68A]">Owned</span>
  );
  if (status === "watchlist") return (
    <span className="rounded border border-[#303236] px-2 py-0.5 text-[9px] text-[#B5AA92]">Watchlist</span>
  );
  return (
    <span className="rounded border border-[#6A4A1F] bg-[#2B1F0E] px-2 py-0.5 text-[9px] font-semibold text-[#C9871A]">
      Not owned
    </span>
  );
}

function ScoreBreakdown({ opportunity, copy }: {
  opportunity: IntelligenceOpportunity;
  copy: (typeof intelligenceDictionaries)["eng"];
}) {
  return (
    <div className="grid gap-2.5">
      {Object.entries(opportunity.intelligenceScore.components).map(([key, value]) => (
        <div key={key} className="grid grid-cols-[minmax(120px,1fr)_minmax(90px,1.2fr)_34px] items-center gap-3 text-[10px]">
          <span className="truncate text-[#A09F9A]">
            {copy.component[key as keyof typeof copy.component] ?? key}
          </span>
          <span className="h-1 overflow-hidden rounded-full bg-[#24272A]">
            <i className="block h-full rounded-full bg-[#8F8B80]" style={{ width: `${value}%` }} />
          </span>
          <b className="text-right font-mono font-medium text-[#D7D4CC]">{value.toFixed(0)}</b>
        </div>
      ))}
    </div>
  );
}

function levelLabel(level: BeneficiaryExposure["level"], copy: (typeof intelligenceDictionaries)["eng"]) {
  return copy[levelLabels[level]];
}

function OpportunityCard({ opportunity, copy }: {
  opportunity: IntelligenceOpportunity;
  copy: (typeof intelligenceDictionaries)["eng"];
}) {
  const isNew = opportunity.isNewDiscovery;
  return (
    <article className={cn(
      "dashboard-card overflow-hidden",
      isNew && "ring-1 ring-[#4A3010]/60",
    )}>
      <div className="grid gap-5 border-b border-[#282B2F] p-5 lg:grid-cols-[165px_minmax(0,1fr)_220px]">
        {/* ── Ticker col ── */}
        <div>
          <div className="flex flex-wrap items-center gap-2">
            {isNew && (
              <span className="inline-flex items-center gap-1 rounded-full border border-[#6A4A1F] bg-[#2B1F0E] px-2.5 py-1 text-[9px] font-bold uppercase tracking-wide text-[#C9871A]">
                <Sparkles className="h-2.5 w-2.5" /> New discovery
              </span>
            )}
            {!isNew && (
              <span className="inline-flex rounded-full border border-[#34443A] bg-[#172019] px-2 py-1 text-[9px] font-semibold text-[#7FA68A]">
                {copy.newSignal}
              </span>
            )}
          </div>
          <div className="mt-3 flex items-baseline gap-2">
            <strong className="text-2xl font-semibold">{opportunity.ticker}</strong>
            <span className="font-mono text-lg text-[#B5AA92]">
              {opportunity.intelligenceScore.total.toFixed(0)}
            </span>
            <span className="text-xs text-[#686A6D]">/100</span>
            <div className="ml-2 flex items-center gap-2 text-xs">
              <span className="flex items-center gap-1 rounded bg-[#2B1F0E] px-1.5 py-0.5 text-[#C9871A]" title="Discovery Score">
                <Sparkles className="h-3 w-3" /> {opportunity.intelligenceScore.discovery?.toFixed(0) ?? "—"}
              </span>
              <span className="flex items-center gap-1 rounded bg-[#0F2013] px-1.5 py-0.5 text-[#6DB87D]" title="Investment Score">
                <TrendingUp className="h-3 w-3" /> {opportunity.intelligenceScore.investment?.toFixed(0) ?? "—"}
              </span>
            </div>
            <ScoreVelocityBadge velocity={opportunity.scoreVelocity} />
          </div>
          <p className="mt-0.5 truncate text-xs text-[#A09F9A]">{opportunity.company}</p>
          <p className="mt-2 text-[10px] text-[#686A6D]">{copy.currentPrice}: {money(opportunity.currentPrice)}</p>
          {(opportunity.marketCap || opportunity.marketCapCategory) && (
            <div className="mt-2 text-[10px] text-[#686A6D]">
              <div className="mb-0.5">Market Cap</div>
              {opportunity.marketCap && (
                <div className="text-xs font-medium text-[#D7D4CC]">
                  ${(opportunity.marketCap / 1e9).toFixed(1)}B
                </div>
              )}
              {opportunity.marketCapCategory && (
                <div className={cn(
                  !opportunity.marketCap ? "text-xs font-medium text-[#D7D4CC] capitalize" : "text-[10px] text-[#A09F9A]"
                )}>
                  {opportunity.marketCapCategory}
                </div>
              )}
            </div>
          )}
          <div className="mt-2">
            <PortfolioStatusBadge status={opportunity.portfolioStatus} />
          </div>
          {opportunity.discoveryChain && (
            <DiscoveryChainBadge chain={opportunity.discoveryChain} />
          )}
        </div>

        {/* ── Trend / why / catalysts ── */}
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-sm font-medium text-[#D7D4CC]">{opportunity.trend.name}</span>
            <span className="rounded-full border border-[#303236] px-2 py-1 text-[9px] text-[#A09F9A]">
              {levelLabel(opportunity.exposure.level, copy)}
            </span>
          </div>
          <p className="mt-1.5 text-xs leading-5 text-[#686A6D]">{opportunity.exposure.explanation}</p>
          {opportunity.exposure.evidenceQuote && (
            <div className="mt-3 pl-3 py-2 pr-2 border-l-2 border-[#4A4B4E] text-[11px] italic leading-relaxed text-[#A09F9A] bg-[#1A1A1B] rounded-r">
              "{opportunity.exposure.evidenceQuote}"
            </div>
          )}
          <div className="mt-4 grid gap-4 sm:grid-cols-3">
            <div className="min-w-0">
              <h3 className="flex items-center gap-1.5 text-[10px] font-medium uppercase tracking-wide text-[#A09F9A]">
                <Sparkles className="h-3 w-3" /> {copy.whyNow}
              </h3>
              <ul className="mt-2 grid gap-1.5 text-xs leading-5 text-[#D0CFCA]">
                {opportunity.whyNow.map((item) => <li key={item} className="break-words">· {item}</li>)}
              </ul>
            </div>
            <div className="min-w-0">
              <h3 className="flex items-center gap-1.5 text-[10px] font-medium uppercase tracking-wide text-[#A09F9A]">
                <CheckCircle2 className="h-3 w-3" /> {copy.catalysts}
              </h3>
              <ul className="mt-2 grid gap-1.5 text-xs leading-5 text-[#D0CFCA]">
                {opportunity.catalysts.map((item) => <li key={item} className="break-words">· {item}</li>)}
              </ul>
            </div>
            <div className="min-w-0">
              <h3 className="flex items-center gap-1.5 text-[10px] font-medium uppercase tracking-wide text-[#A09F9A]">
                <ShieldAlert className="h-3 w-3" /> {copy.risks}
              </h3>
              <ul className="mt-2 grid gap-1.5 text-xs leading-5 text-[#D0CFCA]">
                {opportunity.risks.map((item) => <li key={item} className="break-words">· {item}</li>)}
              </ul>
            </div>
          </div>
        </div>

        {/* ── Score breakdown ── */}
        <div>
          <h3 className="mb-3 flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
            <Gauge className="h-3 w-3" /> {copy.scoreBreakdown}
          </h3>
          <ScoreBreakdown opportunity={opportunity} copy={copy} />
          <div className="mt-4 flex items-center justify-between border-t border-[#282B2F] pt-3 text-[10px] text-[#686A6D]">
            <span>{copy.confidence}</span>
            <b className="font-mono text-[#D7D4CC]">{opportunity.confidence.toFixed(0)}%</b>
          </div>
          {opportunity.managementCommentary && (
            <div className="mt-4 border-t border-[#282B2F] pt-3">
              <h3 className="mb-2 flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
                Management Signals
              </h3>
              <ManagementSignalsBlock commentary={opportunity.managementCommentary} score={opportunity.managementChangeScore} />
            </div>
          )}
          {opportunity.analystConsensus && (
            <div className="mt-4 border-t border-[#282B2F] pt-3">
              <h3 className="mb-2 flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
                Analyst Outlook
              </h3>
              <div className="grid gap-1.5 text-xs">
                {opportunity.analystConsensus.rating && (
                  <div className="font-medium text-[#D7D4CC]">
                    {opportunity.analystConsensus.rating}
                  </div>
                )}
                {opportunity.analystConsensus.analystCount && (
                  <div className="text-[#A09F9A]">
                    {opportunity.analystConsensus.analystCount} Analysts
                  </div>
                )}
                {opportunity.analystConsensus.meanTarget && (
                  <div className="text-[#686A6D]">
                    Avg Target: ${opportunity.analystConsensus.meanTarget.toFixed(1)}
                    {opportunity.currentPrice && opportunity.currentPrice > 0 && (
                      <span className="ml-1">
                        {opportunity.analystConsensus.meanTarget > opportunity.currentPrice ? (
                          <span className="text-[#7FA68A]">(+{((opportunity.analystConsensus.meanTarget / opportunity.currentPrice - 1) * 100).toFixed(0)}%)</span>
                        ) : (
                          <span className="text-[#C9871A]">({((opportunity.analystConsensus.meanTarget / opportunity.currentPrice - 1) * 100).toFixed(0)}%)</span>
                        )}
                      </span>
                    )}
                  </div>
                )}
                {opportunity.bankForecasts?.slice(0, 2).map((bank, i) => (
                  <div key={i} className="text-[#686A6D] flex justify-between">
                    <span>{bank.institution}: ${bank.targetPrice?.toFixed(1)}</span>
                    <span className="text-[10px]">{bank.action}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* ── Evidence ── */}
      <div className="px-5 py-4">
        <h3 className="flex items-center gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
          <Layers3 className="h-3 w-3" /> {copy.evidence}
        </h3>
        <div className="mt-3 grid gap-2 lg:grid-cols-3">
          {opportunity.evidence.map((item, index) => (
            <div key={`${item.label}-${index}`} className="rounded-lg border border-[#282B2F] bg-[#0F1012] p-3">
              <span className={cn(
                "text-[9px] font-medium uppercase tracking-wide",
                item.kind === "fact" ? "text-[#7FA68A]"
                  : item.kind === "calculated_metric" ? "text-[#B5AA92]"
                  : "text-[#A09F9A]",
              )}>
                {copy[evidenceLabels[item.kind]]}
              </span>
              <strong className="mt-2 block text-xs font-medium text-[#D7D4CC]">{item.label}</strong>
              <p className="mt-1 text-[11px] leading-4 text-[#686A6D]">{item.value}</p>
              {item.sourceUrl && (
                <a href={item.sourceUrl} target="_blank" rel="noreferrer"
                  className="mt-2 inline-flex items-center gap-1 text-[10px] text-[#A09F9A] hover:text-white">
                  {copy.source} <ArrowUpRight className="h-3 w-3" />
                </a>
              )}
            </div>
          ))}
        </div>
        <p className="mt-3 flex items-center gap-1.5 text-[9px] text-[#55575A]">
          <Database className="h-3 w-3" />
          {opportunity.snapshotStored ? copy.snapshotStored : copy.snapshotPending}
        </p>
      </div>
    </article>
  );
}

export function IntelligenceOpportunitiesPage() {
  const [language, setLanguage] = useState<Language>("rus");
  const [state, setState] = useState<{
    data: OpportunitiesResponse | null;
    failed: boolean;
    error: string | null;
  }>({ data: null, failed: false, error: null });
  const [requestKey, setRequestKey] = useState(0);
  const [stale, setStale] = useState(false);
  const [activeTab, setActiveTab] = useState<Tab>("all");

  // Filters
  const [minScore, setMinScore] = useState("0");
  const [sector, setSector] = useState("all");
  const [trend, setTrend] = useState("all");
  const [level, setLevel] = useState("all");
  const [search, setSearch] = useState("");
  const [marketCap, setMarketCap] = useState("all");
  const [velocityMin, setVelocityMin] = useState("0");

  const copy = intelligenceDictionaries[language];

  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    loadOpportunities(controller.signal)
      .then((data) => {
        if (active) {
          setState({ data, failed: false, error: null });
          setStale(Date.now() - new Date(data.updatedAt).getTime() > 86_400_000);
        }
      })
      .catch((error: unknown) => {
        if (active && !controller.signal.aborted)
          setState({ data: null, failed: true, error: error instanceof Error ? error.message : copy.unavailable });
      });
    return () => { active = false; controller.abort(); };
  }, [requestKey, copy.unavailable]);

  const sectors = useMemo(
    () => Array.from(new Set(state.data?.opportunities.map((item) => item.sector) ?? [])),
    [state.data],
  );

  const applyFilters = (items: IntelligenceOpportunity[]) =>
    items.filter(
      (item) =>
        item.intelligenceScore.total >= Number(minScore) &&
        item.scoreVelocity >= Number(velocityMin) &&
        (sector === "all" || item.sector === sector) &&
        (trend === "all" || item.trend.id === trend) &&
        (level === "all" || item.exposure.level === level) &&
        (marketCap === "all" || COMPANY_UNIVERSE_CAP[item.ticker] === marketCap || marketCap === "all") &&
        (!search.trim() || `${item.ticker} ${item.company}`.toLowerCase().includes(search.trim().toLowerCase())),
    );

  const allOpps = state.data?.opportunities ?? [];
  const discoveries = allOpps.filter((o) => o.isNewDiscovery);
  const emerging = allOpps.filter((o) => o.scoreVelocity >= 5).sort((a, b) => b.scoreVelocity - a.scoreVelocity);

  const tabItems: IntelligenceOpportunity[] = activeTab === "discoveries"
    ? applyFilters(discoveries)
    : activeTab === "emerging"
    ? applyFilters(emerging)
    : applyFilters(allOpps);

  const stats = state.data?.pipelineStats;

  return (
    <main className="min-h-screen bg-[#0B0C0D] text-[#F1F1EF]">
      <header className="sticky top-0 z-50 border-b border-[#282B2F] bg-[#0F1012]/95 backdrop-blur-xl">
        <div className="dashboard-container flex h-16 items-center justify-between">
          <div className="flex items-center gap-4">
            <Link href="/" className="flex items-center gap-2.5">
              <span className="grid h-7 w-7 place-items-center rounded-md bg-[#B5AA92] text-[10px] font-bold text-[#0B0C0D]">FS</span>
              <span className="text-sm font-semibold">FinScope</span>
            </Link>
            <span className="h-4 w-px bg-[#282B2F]" />
            <span className="text-xs text-[#A09F9A]">{copy.intelligence}</span>
          </div>
          <div className="flex items-center gap-3">
            <span className="hidden items-center gap-1.5 text-[9px] uppercase tracking-wide text-[#686A6D] sm:inline-flex">
              <i className="h-1.5 w-1.5 rounded-full bg-[#7FA68A]" /> {copy.live}
            </span>
            <LanguageSwitcher value={language} onChange={setLanguage} />
          </div>
        </div>
      </header>

      <div className="dashboard-container grid gap-8 py-8 lg:grid-cols-[190px_minmax(0,1fr)]">
        <aside>
          <Link href="/" className="mb-7 inline-flex items-center gap-2 text-xs text-[#686A6D] transition hover:text-[#D7D4CC]">
            <ArrowLeft className="h-3.5 w-3.5" /> FinScope
          </Link>
          <nav className="grid gap-1 text-sm">
            <Link href="/intelligence" className="rounded-lg px-3 py-2.5 text-[#686A6D] hover:text-[#D7D4CC]">{copy.overview}</Link>
            <Link href="/intelligence/trends" className="rounded-lg px-3 py-2.5 text-[#686A6D] hover:text-[#D7D4CC]">{copy.trends}</Link>
            <span className="rounded-lg border border-[#303236] bg-[#16181B] px-3 py-2.5 font-medium text-[#F1F1EF]">{copy.opportunities}</span>
            <Link href="/intelligence/performance" className="rounded-lg px-3 py-2.5 text-[#686A6D] hover:text-[#D7D4CC]">{copy.performance}</Link>
          </nav>

          {/* Pipeline mini-stats in sidebar */}
          {stats && (
            <div className="mt-6 rounded-lg border border-[#282B2F] bg-[#11131A] p-3">
              <p className="mb-2 text-[9px] uppercase tracking-wider text-[#686A6D]">Engine stats</p>
              {[
                ["Scanned", stats.universeSize],
                ["Candidates", stats.candidateCount],
                ["Deep", stats.deepAnalysisCount],
                ["New", stats.newDiscoveryCount],
              ].map(([label, val]) => (
                <div key={String(label)} className="flex justify-between py-1 text-[10px]">
                  <span className="text-[#686A6D]">{label}</span>
                  <b className="font-mono text-[#D7D4CC]">{val}</b>
                </div>
              ))}
            </div>
          )}
        </aside>

        <section className="min-w-0">
          <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <h1 className="text-2xl font-semibold tracking-[-.035em] md:text-3xl">{copy.title}</h1>
              <p className="mt-2 max-w-3xl text-sm leading-6 text-[#A09F9A]">{copy.subtitle}</p>
            </div>
            {state.data && (
              <span className="text-xs text-[#686A6D]">
                {state.data.pagination.total} signals · {state.data.trends.length} trends
                {stats && ` · ${stats.universeSize} scanned`}
              </span>
            )}
          </div>

          {/* ── Tabs ── */}
          <div className="mt-5 flex gap-1 rounded-lg border border-[#282B2F] bg-[#0F1012] p-1 w-fit">
            {([
              ["all", "All opportunities", allOpps.length],
              ["discoveries", "New discoveries", discoveries.length],
              ["emerging", "Emerging", emerging.length],
            ] as [Tab, string, number][]).map(([id, label, count]) => (
              <button
                key={id}
                type="button"
                onClick={() => setActiveTab(id)}
                className={cn(
                  "flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition",
                  activeTab === id
                    ? id === "discoveries"
                      ? "bg-[#2B1F0E] text-[#C9871A] border border-[#4A3010]"
                      : id === "emerging"
                      ? "bg-[#0E1A10] text-[#7FA68A] border border-[#2D5035]"
                      : "bg-[#16181B] text-[#D7D4CC]"
                    : "text-[#686A6D] hover:text-[#A09F9A]",
                )}
              >
                {id === "discoveries" && <Sparkles className="h-3 w-3" />}
                {id === "emerging" && <TrendingUp className="h-3 w-3" />}
                {id === "all" && <Zap className="h-3 w-3" />}
                {label}
                <span className="rounded-full bg-[#282B2F] px-1.5 py-0.5 text-[9px] font-mono">{count}</span>
              </button>
            ))}
          </div>

          {/* ── Filters ── */}
          <div className="dashboard-card mt-4 grid gap-3 p-4 sm:grid-cols-2 xl:grid-cols-4 2xl:grid-cols-7">
            <label className="grid gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
              Ticker / company
              <input value={search} onChange={(e) => setSearch(e.target.value)} placeholder="POWL"
                className="rounded-lg border border-[#282B2F] bg-[#0F1012] px-3 py-2 text-xs normal-case text-[#D7D4CC] outline-none" />
            </label>
            <label className="grid gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
              {copy.minScore}
              <select value={minScore} onChange={(e) => setMinScore(e.target.value)}
                className="rounded-lg border border-[#282B2F] bg-[#0F1012] px-3 py-2 text-xs normal-case text-[#D7D4CC] outline-none">
                <option value="0">0+</option>
                <option value="60">60+</option>
                <option value="70">70+</option>
                <option value="80">80+</option>
              </select>
            </label>
            <label className="grid gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
              Score velocity
              <select value={velocityMin} onChange={(e) => setVelocityMin(e.target.value)}
                className="rounded-lg border border-[#282B2F] bg-[#0F1012] px-3 py-2 text-xs normal-case text-[#D7D4CC] outline-none">
                <option value="0">Any</option>
                <option value="3">+3 / 7d</option>
                <option value="5">+5 / 7d</option>
                <option value="10">+10 / 7d</option>
              </select>
            </label>
            <label className="grid gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
              Sector
              <select value={sector} onChange={(e) => setSector(e.target.value)}
                className="rounded-lg border border-[#282B2F] bg-[#0F1012] px-3 py-2 text-xs normal-case text-[#D7D4CC] outline-none">
                <option value="all">{copy.allSectors}</option>
                {sectors.map((item) => <option key={item}>{item}</option>)}
              </select>
            </label>
            <label className="grid gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
              Trend
              <select value={trend} onChange={(e) => setTrend(e.target.value)}
                className="rounded-lg border border-[#282B2F] bg-[#0F1012] px-3 py-2 text-xs normal-case text-[#D7D4CC] outline-none">
                <option value="all">{copy.allTrends}</option>
                {state.data?.trends.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
              </select>
            </label>
            <label className="grid gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
              Beneficiary
              <select value={level} onChange={(e) => setLevel(e.target.value)}
                className="rounded-lg border border-[#282B2F] bg-[#0F1012] px-3 py-2 text-xs normal-case text-[#D7D4CC] outline-none">
                <option value="all">{copy.allLevels}</option>
                <option value="direct">{copy.direct}</option>
                <option value="second_order">{copy.secondOrder}</option>
                <option value="third_order">{copy.thirdOrder}</option>
              </select>
            </label>
            <label className="grid gap-1.5 text-[10px] uppercase tracking-wide text-[#686A6D]">
              Market cap
              <select value={marketCap} onChange={(e) => setMarketCap(e.target.value)}
                className="rounded-lg border border-[#282B2F] bg-[#0F1012] px-3 py-2 text-xs normal-case text-[#D7D4CC] outline-none">
                <option value="all">All</option>
                <option value="large">Large</option>
                <option value="mid">Mid</option>
                <option value="small">Small</option>
              </select>
            </label>
          </div>

          {/* ── Emerging tab header ── */}
          {activeTab === "emerging" && (
            <div className="mt-4 rounded-lg border border-[#2D5035] bg-[#0E1A10] px-4 py-3 text-xs text-[#7FA68A]">
              <TrendingUp className="inline h-3.5 w-3.5 mr-1.5" />
              Showing companies where the Intelligence Score rose by +5 or more in the past 7 days — even if their absolute score isn&apos;t in the top bucket yet.
            </div>
          )}

          {/* ── Opportunity list ── */}
          {!state.data && !state.failed ? (
            <div className="mt-5 grid gap-4" data-testid="opportunities-loading">
              <Skeleton className="h-64" />
              <Skeleton className="h-64" />
            </div>
          ) : state.failed ? (
            <div className="dashboard-card mt-5 flex flex-wrap items-center gap-3 p-6 text-sm text-[#A09F9A]">
              <ShieldAlert className="h-4 w-4 text-[#B77B78]" />
              <span>{state.error || copy.unavailable}</span>
              <button type="button"
                onClick={() => { setState({ data: null, failed: false, error: null }); setRequestKey((v) => v + 1); }}
                className="ml-auto rounded-md border border-[#383B3F] px-3 py-1.5 text-xs text-[#D7D4CC] hover:bg-white/[.04]">
                Retry
              </button>
            </div>
          ) : tabItems.length ? (
            <div className="mt-5 grid gap-4">
              {tabItems.map((opportunity) => (
                <OpportunityCard
                  key={`${opportunity.ticker}-${opportunity.trend.id}`}
                  opportunity={opportunity}
                  copy={copy}
                />
              ))}
            </div>
          ) : (
            <div className="dashboard-card mt-5 p-8 text-center text-sm text-[#686A6D]">
              {activeTab === "discoveries"
                ? "No new discoveries yet — all scanned companies are already in your portfolio/watchlist."
                : activeTab === "emerging"
                ? "No rapidly rising signals right now. Check back after the next market scan."
                : copy.noSignals}
            </div>
          )}
        </section>
      </div>
    </main>
  );
}

// Client-side market cap tier lookup (mirrors backend universe.py)
const COMPANY_UNIVERSE_CAP: Record<string, string> = {};
