"use client";
import { useEffect, useState } from "react";
import {
  fallbackCompany,
  type Ticker,
} from "../../../entities/company/model/catalog";
import type { CompanyData } from "../../../entities/company/model/types";
import { loadCompany } from "../../../shared/api/company";
import {
  dictionaries,
  type AppTab,
  type Language,
} from "../../../shared/config/i18n";
import type { TransactionFilterValue } from "../../../features/transaction-filter/ui/transaction-filter";
import { AppHeader } from "../../../widgets/app-header/ui/app-header";
import { CompanyOverview } from "../../../widgets/company-overview/ui/company-overview";
import { ActivityOverview } from "../../../widgets/activity-overview/ui/activity-overview";
import { InsiderActivity } from "../../../widgets/insider-activity/ui/insider-activity";
import { Methodology } from "../../../widgets/methodology/ui/methodology";
import { NewsDashboard } from "../../../widgets/news-dashboard/ui/news-dashboard";
import { PortfolioDashboard } from "../../../widgets/portfolio-dashboard/ui/portfolio-dashboard";
import { ReportsDashboard } from "../../../widgets/reports-dashboard/ui/reports-dashboard";
import { AnalystForecast } from "../../../widgets/analyst-forecast/ui/analyst-forecast";

export function InsiderWatchPage() {
  const [ticker, setTicker] = useState<Ticker>("NVDA"),
    [data, setData] = useState<CompanyData>(fallbackCompany("NVDA")),
    [loading, setLoading] = useState(true),
    [filter, setFilter] = useState<TransactionFilterValue>("ALL"),
    [language, setLanguage] = useState<Language>("rus"),
    [tab, setTab] = useState<AppTab>("insiders");
  const copy = dictionaries[language];
  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    loadCompany(ticker, controller.signal)
      .then((company) => {
        if (active) setData(company);
      })
      .catch(() => {
        if (active) setData(fallbackCompany(ticker));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
      controller.abort();
    };
  }, [ticker]);
  const selectTicker = (next: Ticker) => {
    setLoading(true);
    setTicker(next);
  };
  return (
    <main className="min-h-screen bg-[#0B0C0D] text-[#F1F1EF]">
      <AppHeader
        tab={tab}
        onTabChange={setTab}
        language={language}
        onLanguageChange={setLanguage}
        copy={copy}
      />
      {(tab === "insiders" || tab === "reports") && (
        <CompanyOverview
          data={data}
          ticker={ticker}
          loading={loading}
          onTickerChange={selectTicker}
          copy={copy}
          variant={tab}
        />
      )}{" "}
      {tab === "insiders" && (
        <>
          <ActivityOverview transactions={data.transactions} copy={copy} />
          <InsiderActivity
            transactions={data.transactions}
            filter={filter}
            onFilterChange={setFilter}
            copy={copy}
          />
          <Methodology copy={copy} />
        </>
      )}
      {tab === "reports" && (
        <>
          <AnalystForecast ticker={ticker} copy={copy} />
          <ReportsDashboard data={data} copy={copy} />
        </>
      )}{" "}
      {tab === "news" && <NewsDashboard initialTicker={ticker} copy={copy} />}{" "}
      {tab === "portfolio" && <PortfolioDashboard copy={copy} />}
    </main>
  );
}
