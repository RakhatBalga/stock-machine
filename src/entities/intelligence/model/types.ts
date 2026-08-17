export type EvidenceKind = "fact" | "model_inference" | "calculated_metric";
export type PortfolioStatus = "owned" | "watchlist" | "new";

export type IntelligenceEvidence = {
  label: string;
  value: string;
  kind: EvidenceKind;
  sourceUrl: string | null;
  documentId: string | null;
};

export type DiscoveryStep = {
  label: string;
  kind: "trend" | "industry" | "product" | "company";
};

export type DiscoveryChain = {
  steps: DiscoveryStep[];
  relationType: string;
  order: "direct" | "second_order" | "third_order";
} | null;

export type IntelligenceTrend = {
  id: string;
  name: string;
  description: string;
  category: string;
  score: number;
  confidence: number;
  velocity: number;
  firstDetected: string;
  companyCount: number;
  industriesAffected: number;
  independentSources: number;
  secConfirmations: number;
  factors: string[];
  scoreHistory: { date: string; score: number }[];
  supportingNews: { title?: string; url?: string; source?: string }[];
  relatedCompanies: string[];
  detectedAt: string;
  updatedAt: string;
  crowdingScore: number;
  lifecycleState: string;
};

export type BeneficiaryExposure = {
  trendId: string;
  level: "direct" | "second_order" | "third_order";
  score: number;
  explanation: string;
  evidenceQuote?: string | null;
};

export type IntelligenceScore = {
  total: number;
  discovery: number;
  investment: number;
  components: Record<string, number>;
  weights: Record<string, any>;
};

export type FundamentalAcceleration = {
  revenueGrowth: number[];
  revenueAcceleration: number;
  netIncomeDirection: string;
  cashDirection: string;
  signal: string;
};

export type SecReportComparison = {
  latestPeriod: string | null;
  previousPeriod: string | null;
  revenueChange: number | null;
  netIncomeChange: number | null;
  assetsChange: number | null;
  cashChange: number | null;
  operatingCashFlowChange: number | null;
  guidanceChange: string;
  demandSignal: string;
  capexDirection: string;
  backlogDirection: string;
  marginSignal: string;
  managementTone: string;
  filingUrl: string | null;
};

export type AnalystConsensus = {
  ticker: string;
  rating: string | null;
  meanTarget: number | null;
  highTarget: number | null;
  lowTarget: number | null;
  analystCount: number | null;
  updatedAt: string | null;
};

export type BankForecast = {
  institution: string;
  rating: string | null;
  targetPrice: number | null;
  previousTarget: number | null;
  upside: number | null;
  publishedAt: string | null;
  sourceUrl: string | null;
  action: string | null;
};

export type IntelligenceOpportunity = {
  ticker: string;
  company: string;
  sector: string;
  trend: IntelligenceTrend;
  exposure: BeneficiaryExposure;
  intelligenceScore: IntelligenceScore;
  confidence: number;
  whyNow: string[];
  catalysts: string[];
  risks: string[];
  evidence: IntelligenceEvidence[];
  acceleration: FundamentalAcceleration;
  secComparison: SecReportComparison;
  currentPrice: number | null;
  snapshotStored: boolean;
  // Discovery fields
  isNewDiscovery: boolean;
  portfolioStatus: PortfolioStatus;
  discoveryChain: DiscoveryChain;
  scoreVelocity: number;
  managementChangeScore: number;
  managementCommentary: {
    guidance: { value: string, evidence?: string } | string;
    demand: { value: string, evidence?: string } | string;
    capex: { value: string, evidence?: string } | string;
    margin_outlook: { value: string, evidence?: string } | string;
    backlog: { value: string, evidence?: string } | string;
    confidence: number;
    // New fields
    pricing?: { value: string, evidence?: string };
    capacity?: { value: string, evidence?: string };
    customer_demand?: { value: string, evidence?: string };
  } | null;
  marketCap: number | null;
  marketCapCategory: string | null;
  analystConsensus: AnalystConsensus | null;
  bankForecasts: BankForecast[];
  updatedAt: string | null;
  sourceErrors: string[];
};

export type PipelineStats = {
  universeSize: number;
  candidateCount: number;
  deepAnalysisCount: number;
  opportunityCount: number;
  newDiscoveryCount: number;
  activeTrends: number;
};

export type OpportunitiesResponse = {
  trends: IntelligenceTrend[];
  opportunities: IntelligenceOpportunity[];
  pagination: { offset: number; limit: number; total: number };
  pipelineStats: PipelineStats;
  updatedAt: string;
};

export type DiscoveryFeedResponse = {
  topOpportunities: IntelligenceOpportunity[];
  newDiscoveries: IntelligenceOpportunity[];
  emerging: IntelligenceOpportunity[];
  trends: IntelligenceTrend[];
  pipelineStats: PipelineStats;
  updatedAt: string;
};

export type IntelligenceOverview = {
  activeOpportunities: number;
  activeTrends: number;
  highestIntelligenceScore: number | null;
  lastUpdatedAt: string;
  topOpportunities: IntelligenceOpportunity[];
  topTrends: IntelligenceTrend[];
  beneficiaryDistribution: { direct: number; secondOrder: number; thirdOrder: number };
  // Discovery engine stats
  companiesScanned: number;
  candidates: number;
  deepAnalyses: number;
  opportunities: number;
  newDiscoveries: number;
};

export type SignalSnapshot = {
  id: number;
  ticker: string;
  createdAt: string;
  stockPrice: number | null;
  intelligenceScore: number;
  componentScores: Record<string, number>;
  trendId: string;
  trendScore: number;
  confidence: number;
  beneficiaryLevel: string;
  algorithmVersion: string;
  isNewDiscovery: boolean;
  scoreVelocity: number;
  currentPrice: number | null;
  returnSinceSignal: number | null;
  excessReturn: number | null;
  returnStatus: string;
};

export type IntelligencePerformance = {
  totalSnapshots: number;
  snapshotsByTicker: Record<string, number>;
  averageIntelligenceScore: number | null;
  averageReturn: number | null;
  averageExcessReturn: number | null;
  signalHistory: SignalSnapshot[];
  updatedAt: string;
};
