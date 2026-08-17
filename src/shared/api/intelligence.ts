import type {
  DiscoveryFeedResponse,
  IntelligenceOverview,
  IntelligencePerformance,
  IntelligenceTrend,
  OpportunitiesResponse,
} from "../../entities/intelligence/model/types";
import { apiFetch } from "./client";

export async function loadOpportunities(
  signal?: AbortSignal,
  params?: {
    portfolioTickers?: string[];
    minimumScore?: number;
    sector?: string;
    trend?: string;
    beneficiaryLevel?: string;
    discoveryOnly?: boolean;
    scoreVelocityMin?: number;
    marketCapTier?: string;
    search?: string;
    offset?: number;
    limit?: number;
  },
): Promise<OpportunitiesResponse> {
  const query = new URLSearchParams();
  if (params?.portfolioTickers?.length)
    query.set("portfolio_tickers", params.portfolioTickers.join(","));
  if (params?.minimumScore) query.set("minimum_score", String(params.minimumScore));
  if (params?.sector) query.set("sector", params.sector);
  if (params?.trend) query.set("trend", params.trend);
  if (params?.beneficiaryLevel) query.set("beneficiary_level", params.beneficiaryLevel);
  if (params?.discoveryOnly) query.set("discovery_only", "true");
  if (params?.scoreVelocityMin != null) query.set("score_velocity_min", String(params.scoreVelocityMin));
  if (params?.marketCapTier) query.set("market_cap_tier", params.marketCapTier);
  if (params?.search) query.set("search", params.search);
  if (params?.offset) query.set("offset", String(params.offset));
  if (params?.limit) query.set("limit", String(params.limit));
  const qs = query.toString();
  return apiFetch(`/api/v1/intelligence/opportunities${qs ? `?${qs}` : ""}`, { signal });
}

export async function loadDiscoveryFeed(
  signal?: AbortSignal,
  params?: {
    portfolioTickers?: string[];
    velocityThreshold?: number;
    limitPerBucket?: number;
  },
): Promise<DiscoveryFeedResponse> {
  const query = new URLSearchParams();
  if (params?.portfolioTickers?.length)
    query.set("portfolio_tickers", params.portfolioTickers.join(","));
  if (params?.velocityThreshold != null)
    query.set("velocity_threshold", String(params.velocityThreshold));
  if (params?.limitPerBucket)
    query.set("limit_per_bucket", String(params.limitPerBucket));
  const qs = query.toString();
  return apiFetch(`/api/v1/intelligence/discovery-feed${qs ? `?${qs}` : ""}`, { signal });
}

export async function loadIntelligenceOverview(
  signal?: AbortSignal,
  portfolioTickers?: string[],
) {
  const query = portfolioTickers?.length
    ? `?portfolio_tickers=${portfolioTickers.join(",")}`
    : "";
  return apiFetch<IntelligenceOverview>(`/api/v1/intelligence/overview${query}`, { signal });
}

export async function loadTrends(signal?: AbortSignal) {
  return (
    await apiFetch<{ items: IntelligenceTrend[] }>("/api/v1/intelligence/trends", { signal })
  ).items;
}

export async function loadPerformance(signal?: AbortSignal) {
  return apiFetch<IntelligencePerformance>("/api/v1/intelligence/performance", { signal });
}

export async function loadUniverseInfo(signal?: AbortSignal) {
  return apiFetch<{
    totalCompanies: number;
    screeningConfig: Record<string, number | string>;
    bySector: Record<string, number>;
    source: string;
  }>("/api/v1/intelligence/universe", { signal });
}
