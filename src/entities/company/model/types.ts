export type Signal =
  "ROUTINE SALE" | "PRE-PLANNED" | "CLUSTER SELLING" | "CONFIDENCE SIGNAL";
export type Transaction = {
  owner: string;
  title: string;
  date: string;
  type: "BUY" | "SELL";
  shares: number;
  price: number | null;
  value: number | null;
  positionShare: number | null;
  signal: Signal;
  planned: boolean;
  filingUrl: string;
};
export type FinancePoint = {
  year: string;
  revenue: number | null;
  netIncome: number | null;
};
export type Filing = {
  form: string;
  date: string;
  description: string;
  url: string;
};
export type QuarterReport = {
  id: string;
  fiscalYear: number;
  period: "Q1" | "Q2" | "Q3";
  start: string;
  end: string;
  filed: string;
  revenue: number | null;
  netIncome: number | null;
  assets: number | null;
  cash: number | null;
  form: string;
  filingUrl: string;
};
export type CompanyData = {
  ticker: string;
  name: string;
  cik: string;
  exchange: string;
  industry: string;
  updatedAt: string;
  transactions: Transaction[];
  financials: FinancePoint[];
  quarters: QuarterReport[];
  filings: Filing[];
  source: "live" | "demo";
};
export type NewsSentiment = "positive" | "negative" | "neutral";
export type NewsSource = {
  title: string;
  source: string;
  publishedAt: string;
  url: string;
  sentiment: string;
};
export type NewsItem = {
  title: string;
  publishedAt: string;
  sentiment: string;
  sourceCount: number;
  sources: NewsSource[];
};
export type CompanySearchResult = {
  ticker: string;
  name: string;
  exchange: string;
  industry: string;
};
export type FxData = {
  base: "USD";
  rates: Record<string, number>;
  updatedAt: string;
  provider: string;
};
export type MarketPricePoint = { timestamp: number; close: number };
export type MarketSeries = {
  ticker: string;
  name: string;
  currency: string;
  currentPrice: number;
  previousClose: number | null;
  marketTime: number;
  points: MarketPricePoint[];
};
export type MarketData = {
  period: string;
  provider: string;
  items: MarketSeries[];
};
export type AnalystRating = {
  firm: string;
  date: string;
  rating: string;
  previousRating: string | null;
  action: string;
  target: number | null;
  previousTarget: number | null;
};
export type AnalystForecast = {
  ticker: string;
  currentPrice: number | null;
  targetLow: number | null;
  targetMean: number | null;
  targetMedian: number | null;
  targetHigh: number | null;
  recommendation: string | null;
  analystCount: number | null;
  recommendations: Record<string, number>;
  ratings: AnalystRating[];
  provider: string;
};
