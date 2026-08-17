import type { CompanyData } from "./types";

export const companies = {
  NVDA: { name:"NVIDIA Corporation", industry:"Semiconductors & AI infrastructure", exchange:"NASDAQ", cik:"1045810" },
  PLTR: { name:"Palantir Technologies", industry:"Enterprise software & AI", exchange:"NASDAQ", cik:"1321655" },
  MU: { name:"Micron Technology", industry:"Memory & storage", exchange:"NASDAQ", cik:"723125" },
} as const;
export type FeaturedTicker = keyof typeof companies;
export type Ticker = string;

export const fallbackCompany = (ticker: Ticker): CompanyData => ({
  ticker,
  ...(companies[ticker as FeaturedTicker] ?? {name:ticker,industry:"Public company",exchange:"U.S. market",cik:"0"}),
  updatedAt:"Prototype snapshot", source:"demo", transactions:[], financials:[], quarters:[], filings:[],
});
