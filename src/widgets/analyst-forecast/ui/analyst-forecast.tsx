"use client";

import { useEffect, useState } from "react";
import {
  ArrowDownRight,
  ArrowUpRight,
  ExternalLink,
  Target,
} from "lucide-react";
import type { AnalystForecast as AnalystForecastData } from "../../../entities/company/model/types";
import { loadAnalystForecast } from "../../../shared/api/company";
import type { Dictionary } from "../../../shared/config/i18n";
import { dateDMY, money } from "../../../shared/lib/format";
import { cn } from "../../../shared/lib/cn";
import { CardTitle, Skeleton } from "../../../shared/ui/dashboard";

function recommendationLabel(value: string | null) {
  if (!value) return "—";
  return value
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

export function AnalystForecast({
  ticker,
  copy,
}: {
  ticker: string;
  copy: Dictionary;
}) {
  const [state, setState] = useState<{
    ticker: string;
    forecast: AnalystForecastData | null;
    failed: boolean;
  }>({ ticker: "", forecast: null, failed: false });

  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    loadAnalystForecast(ticker, controller.signal)
      .then((result) => {
        if (active) setState({ ticker, forecast: result, failed: false });
      })
      .catch(() => {
        if (active) setState({ ticker, forecast: null, failed: true });
      });
    return () => {
      active = false;
      controller.abort();
    };
  }, [ticker]);

  const loading = state.ticker !== ticker;
  const forecast = loading ? null : state.forecast;
  const failed = !loading && state.failed;

  const potential =
    forecast?.targetMean != null && forecast.currentPrice
      ? ((forecast.targetMean - forecast.currentPrice) /
          forecast.currentPrice) *
        100
      : null;

  return (
    <section className="dashboard-container pt-6">
      <div className="dashboard-card overflow-hidden">
        <CardTitle
          aside={
            <a
              href={`https://finance.yahoo.com/quote/${ticker}/analyst-insights/`}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 text-[10px] text-[#686A6D] transition hover:text-[#A09F9A]"
            >
              Yahoo Finance <ExternalLink className="h-3 w-3" />
            </a>
          }
        >
          {copy.analystForecasts}
        </CardTitle>
        {loading ? (
          <div className="grid gap-3 p-5 sm:grid-cols-2 lg:grid-cols-4">
            {[0, 1, 2, 3].map((item) => (
              <Skeleton key={item} className="h-20" />
            ))}
          </div>
        ) : failed || !forecast ? (
          <p className="px-5 py-7 text-sm text-[#686A6D]">
            {copy.noAnalystForecast}
          </p>
        ) : (
          <>
            <div className="grid divide-y divide-[#282B2F] border-b border-[#282B2F] sm:grid-cols-2 sm:divide-x sm:divide-y-0 lg:grid-cols-4">
              <div className="p-5">
                <span className="text-[10px] uppercase tracking-wide text-[#686A6D]">
                  {copy.currentMarketPrice}
                </span>
                <strong className="mt-2 block text-xl font-semibold">
                  {money(forecast.currentPrice)}
                </strong>
              </div>
              <div className="p-5">
                <span className="text-[10px] uppercase tracking-wide text-[#686A6D]">
                  {copy.consensusTarget}
                </span>
                <strong className="mt-2 block text-xl font-semibold">
                  {money(forecast.targetMean)}
                </strong>
                <small className="mt-1 block text-[10px] text-[#686A6D]">
                  {recommendationLabel(forecast.recommendation)}
                </small>
              </div>
              <div className="p-5">
                <span className="text-[10px] uppercase tracking-wide text-[#686A6D]">
                  {copy.forecastPotential}
                </span>
                <strong
                  className={cn(
                    "mt-2 flex items-center gap-1 text-xl font-semibold",
                    potential === null
                      ? "text-[#A09F9A]"
                      : potential >= 0
                        ? "text-[#7FA68A]"
                        : "text-[#B77B78]",
                  )}
                >
                  {potential === null ? (
                    "—"
                  ) : (
                    <>
                      {potential >= 0 ? (
                        <ArrowUpRight className="h-4 w-4" />
                      ) : (
                        <ArrowDownRight className="h-4 w-4" />
                      )}
                      {potential >= 0 ? "+" : ""}
                      {potential.toFixed(1)}%
                    </>
                  )}
                </strong>
              </div>
              <div className="p-5">
                <span className="text-[10px] uppercase tracking-wide text-[#686A6D]">
                  {copy.forecastCoverage}
                </span>
                <strong className="mt-2 block text-xl font-semibold">
                  {forecast.analystCount ?? "—"}
                </strong>
                <small className="mt-1 block text-[10px] text-[#686A6D]">
                  {copy.analysts}
                </small>
              </div>
            </div>
            <div className="flex flex-col gap-3 border-b border-[#282B2F] px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex items-center gap-2 text-xs text-[#A09F9A]">
                <Target className="h-4 w-4 text-[#686A6D]" />
                {copy.targetRange}
              </div>
              <div className="flex items-center gap-3 font-mono text-xs">
                <span>
                  {copy.low}: {money(forecast.targetLow)}
                </span>
                <span className="text-[#3D4043]">—</span>
                <strong className="text-[#D7D4CC]">
                  {copy.mean}: {money(forecast.targetMean)}
                </strong>
                <span className="text-[#3D4043]">—</span>
                <span>
                  {copy.high}: {money(forecast.targetHigh)}
                </span>
              </div>
            </div>
            <div className="px-5 py-4">
              <h3 className="text-sm font-medium text-[#D7D4CC]">
                {copy.latestBankRatings}
              </h3>
            </div>
            {forecast.ratings.length ? (
              <div className="muted-scroll overflow-x-auto">
                <table className="dashboard-table min-w-[760px]">
                  <thead>
                    <tr>
                      <th>{copy.forecastBank}</th>
                      <th>{copy.forecastDate}</th>
                      <th>{copy.forecastRating}</th>
                      <th>{copy.action}</th>
                      <th className="numeric">{copy.priceTarget}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {forecast.ratings.map((rating) => (
                      <tr
                        key={`${rating.firm}-${rating.date}-${rating.target}`}
                      >
                        <td className="font-medium text-[#F1F1EF]">
                          {rating.firm}
                        </td>
                        <td>{dateDMY(rating.date)}</td>
                        <td>
                          {rating.previousRating &&
                          rating.previousRating !== rating.rating ? (
                            <>
                              {rating.previousRating}{" "}
                              <span className="text-[#686A6D]">→</span>{" "}
                              {rating.rating}
                            </>
                          ) : (
                            rating.rating
                          )}
                        </td>
                        <td>{rating.action}</td>
                        <td className="numeric">
                          {rating.previousTarget &&
                          rating.target &&
                          rating.previousTarget !== rating.target ? (
                            <>
                              {money(rating.previousTarget)}{" "}
                              <span className="text-[#686A6D]">→</span>{" "}
                              {money(rating.target)}
                            </>
                          ) : (
                            money(rating.target)
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="px-5 pb-6 text-xs text-[#686A6D]">
                {copy.noBankForecasts}
              </p>
            )}
            <p className="border-t border-[#282B2F] px-5 py-3 text-[10px] leading-4 text-[#686A6D]">
              {copy.forecastDisclaimer}
            </p>
          </>
        )}
      </div>
    </section>
  );
}
