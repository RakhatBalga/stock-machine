import type {
  AnalystForecast,
  CompanyData,
  CompanySearchResult,
  FxData,
  MarketData,
  NewsItem,
} from "../../entities/company/model/types";
import { apiFetch } from "./client";

export async function loadCompany(
  ticker: string,
  signal?: AbortSignal,
): Promise<CompanyData> {
  return apiFetch(`/api/v1/companies/${ticker}`, { signal });
}

export async function loadCompanyNews(
  ticker: string,
  signal?: AbortSignal,
): Promise<NewsItem[]> {
  return (await apiFetch<{ items: NewsItem[] }>(
    `/api/v1/companies/${ticker}/news`,
    { signal },
  )).items;
}

export async function searchCompanies(
  query: string,
  signal?: AbortSignal,
): Promise<CompanySearchResult[]> {
  return (await apiFetch<{ items: CompanySearchResult[] }>(
    `/api/v1/companies/search?q=${encodeURIComponent(query)}`,
    { signal },
  )).items;
}

export async function loadExchangeRates(signal?: AbortSignal): Promise<FxData> {
  return apiFetch("/api/v1/fx", { signal });
}

export async function loadMarketData(
  symbols: string[],
  period: string,
  signal?: AbortSignal,
): Promise<MarketData> {
  const params = new URLSearchParams({ symbols: symbols.join(","), period });
  return apiFetch(`/api/v1/market-data?${params}`, { signal });
}

export async function loadAnalystForecast(
  ticker: string,
  signal?: AbortSignal,
): Promise<AnalystForecast> {
  return apiFetch(`/api/v1/companies/${ticker}/analyst-forecast`, { signal });
}
