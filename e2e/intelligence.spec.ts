import { expect, test } from "@playwright/test";

const trend = {
  id: "ai-infrastructure",
  name: "AI Infrastructure",
  description: "Detected from current sources.",
  category: "Technology",
  score: 82,
  confidence: 78,
  velocity: 12,
  firstDetected: "2026-08-01",
  companyCount: 1,
  factors: ["NVDA: gpu"],
  scoreHistory: [],
  supportingNews: [],
  relatedCompanies: ["NVDA"],
  detectedAt: "2026-08-01",
  updatedAt: "2026-08-17T00:00:00Z",
};

const opportunity = {
  ticker: "NVDA",
  company: "NVIDIA Corporation",
  sector: "Technology",
  trend,
  exposure: { trendId: trend.id, level: "direct", score: 90, explanation: "GPU exposure" },
  intelligenceScore: { total: 75, components: { trendExposure: 90 }, weights: { trendExposure: 1 } },
  confidence: 81,
  whyNow: ["Trend score is 82/100"],
  catalysts: [],
  risks: ["Valuation input is neutral"],
  evidence: [{ label: "SEC filing", value: "Revenue", kind: "fact", sourceUrl: "https://sec.gov", documentId: null }],
  acceleration: { revenueGrowth: [10, 15], revenueAcceleration: 5, netIncomeDirection: "improving", cashDirection: "stable", signal: "accelerating" },
  secComparison: { latestPeriod: "Q2 2026", previousPeriod: "Q1 2026", revenueChange: 10, netIncomeChange: 12, assetsChange: 3, cashChange: 1, operatingCashFlowChange: 8, guidanceChange: "unknown", demandSignal: "improving", capexDirection: "unknown", backlogDirection: "unknown", marginSignal: "stable", managementTone: "unknown", filingUrl: "https://sec.gov" },
  currentPrice: 180,
  snapshotStored: true,
  managementCommentary: null,
  updatedAt: "2026-08-17T00:00:00Z",
  sourceErrors: [],
};

function payload(opportunities = [opportunity]) {
  return { trends: [trend], opportunities, pagination: { offset: 0, limit: 25, total: opportunities.length }, updatedAt: new Date().toISOString() };
}

test("shows a loading state while opportunities are pending", async ({ page }) => {
  await page.route("**/api/v1/intelligence/opportunities", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 500));
    await route.fulfill({ json: payload() });
  });
  await page.goto("/intelligence/opportunities");
  await expect(page.getByTestId("opportunities-loading")).toBeVisible();
  await expect(page.getByText("NVIDIA Corporation")).toBeVisible();
});

test("shows API error and retries", async ({ page }) => {
  let requests = 0;
  await page.route("**/api/v1/intelligence/opportunities", async (route) => {
    requests += 1;
    if (requests === 1) await route.fulfill({ status: 503, json: { detail: "Database unavailable" } });
    else await route.fulfill({ json: payload() });
  });
  await page.goto("/intelligence/opportunities");
  await expect(page.getByText("Database unavailable")).toBeVisible();
  await page.getByRole("button", { name: "Retry" }).click();
  await expect(page.getByText("NVIDIA Corporation")).toBeVisible();
});

test("filters opportunities by score and ticker", async ({ page }) => {
  await page.route("**/api/v1/intelligence/opportunities", (route) => route.fulfill({ json: payload() }));
  await page.goto("/intelligence/opportunities");
  await expect(page.getByText("NVIDIA Corporation")).toBeVisible();
  await page.getByLabel("Минимальный score").selectOption("80");
  await expect(page.getByText("Под выбранные фильтры возможностей нет.")).toBeVisible();
  await page.getByLabel("Минимальный score").selectOption("0");
  await page.getByLabel("Ticker / company").fill("MU");
  await expect(page.getByText("Под выбранные фильтры возможностей нет.")).toBeVisible();
});

test("shows empty state for a successful empty response", async ({ page }) => {
  await page.route("**/api/v1/intelligence/opportunities", (route) => route.fulfill({ json: payload([]) }));
  await page.goto("/intelligence/opportunities");
  await expect(page.getByText("Под выбранные фильтры возможностей нет.")).toBeVisible();
});
