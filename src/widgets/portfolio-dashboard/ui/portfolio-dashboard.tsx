"use client";
import { useEffect, useMemo, useState } from "react";
import {
  AlertCircle,
  ArrowDownRight,
  ArrowUpRight,
  Database,
  WalletCards,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { FxData, MarketData } from "../../../entities/company/model/types";
import type { Dictionary } from "../../../shared/config/i18n";
import { loadExchangeRates, loadMarketData } from "../../../shared/api/company";
import { dateDMY, inCurrency } from "../../../shared/lib/format";
import { PageTitle, Skeleton } from "../../../shared/ui/dashboard";
import { cn } from "../../../shared/lib/cn";

const positions = [
  {
    ticker: "MU",
    quantity: 2,
    entry: 679.06,
    snapshotPrice: 972.5,
    color: "#D7D4CC",
  },
  {
    ticker: "NBIS",
    quantity: 6,
    entry: 215.26,
    snapshotPrice: 277.29,
    color: "#AAA7A0",
  },
  {
    ticker: "CRWV",
    quantity: 10,
    entry: 114.26,
    snapshotPrice: 105.15,
    color: "#777B80",
  },
  {
    ticker: "APLD",
    quantity: 22,
    entry: 45.67,
    snapshotPrice: 31.31,
    color: "#505358",
  },
];
const currencies = [
  "KZT",
  "USD",
  "EUR",
  "GBP",
  "CHF",
  "JPY",
  "CNY",
  "CAD",
  "AUD",
];
const periods = ["1D", "1W", "1M", "3M", "1Y", "ALL"] as const;
const periodRanges: Record<(typeof periods)[number], string> = {
  "1D": "1d",
  "1W": "5d",
  "1M": "1mo",
  "3M": "3mo",
  "1Y": "1y",
  ALL: "5y",
};

export function PortfolioDashboard({ copy }: { copy: Dictionary }) {
  const [currency, setCurrency] = useState("USD"),
    [fx, setFx] = useState<FxData | null>(null),
    [period, setPeriod] = useState<(typeof periods)[number]>("1Y"),
    [market, setMarket] = useState<MarketData | null>(null),
    [marketLoading, setMarketLoading] = useState(true),
    [marketError, setMarketError] = useState(false);
  useEffect(() => {
    const controller = new AbortController();
    loadExchangeRates(controller.signal)
      .then(setFx)
      .catch(() => setFx(null));
    return () => controller.abort();
  }, []);
  useEffect(() => {
    const controller = new AbortController();
    let active = true;
    loadMarketData(
      positions.map((item) => item.ticker),
      periodRanges[period],
      controller.signal,
    )
      .then((data) => {
        if (active) {
          setMarket(data);
          setMarketError(false);
        }
      })
      .catch(() => {
        if (active) setMarketError(true);
      })
      .finally(() => {
        if (active) setMarketLoading(false);
      });
    return () => {
      active = false;
      controller.abort();
    };
  }, [period]);
  const rows = useMemo(
    () =>
      positions.map((item) => {
        const live = market?.items.find(
          (series) => series.ticker === item.ticker,
        );
        const price = live?.currentPrice ?? item.snapshotPrice;
        const value = item.quantity * price,
          cost = item.quantity * item.entry,
          profit = value - cost;
        return {
          ...item,
          price,
          value,
          cost,
          profit,
          growth: (profit / cost) * 100,
          live: Boolean(live),
        };
      }),
    [market],
  );
  const total = rows.reduce((sum, item) => sum + item.value, 0),
    cost = rows.reduce((sum, item) => sum + item.cost, 0),
    profit = total - cost,
    rate = fx?.rates[currency] ?? 1;
  const performance = useMemo(() => {
    if (!market?.items.length) return [];
    const lengths = market.items
      .map((item) => item.points.length)
      .filter(Boolean);
    if (!lengths.length) return [];
    const count = Math.min(...lengths, 120);
    const first = market.items[0];
    return Array.from({ length: count }, (_, index) => {
      const pointIndex = first.points.length - count + index;
      const timestamp = first.points[pointIndex]?.timestamp ?? 0;
      const value = positions.reduce((sum, position) => {
        const series = market.items.find(
          (item) => item.ticker === position.ticker,
        );
        const seriesPoint =
          series?.points[series.points.length - count + index];
        return (
          sum +
          position.quantity *
            (seriesPoint?.close ??
              series?.currentPrice ??
              position.snapshotPrice)
        );
      }, 0);
      return {
        timestamp,
        label: new Date(timestamp * 1000).toLocaleDateString("en-US", {
          month: "short",
          day: "numeric",
        }),
        value,
      };
    });
  }, [market]);
  const marketTime = Math.max(
    ...(market?.items.map((item) => item.marketTime) ?? [0]),
  );
  return (
    <section className="dashboard-container py-9 md:py-12">
      <PageTitle
        title={copy.portfolioTitle}
        description={copy.portfolioHint}
        action={
          <label className="flex items-center gap-3 text-xs text-[#A09F9A]">
            {copy.currency}
            <select
              value={currency}
              onChange={(event) => setCurrency(event.target.value)}
              className="min-w-24 rounded-lg border border-[#282B2F] bg-[#121416] px-3 py-2 text-xs font-medium text-white outline-none focus:border-[#44474A]"
            >
              {currencies
                .filter((item) => item === "USD" || fx?.rates[item])
                .map((item) => (
                  <option key={item}>{item}</option>
                ))}
            </select>
          </label>
        }
      />
      {marketError && (
        <div className="mt-5 flex items-center gap-2 rounded-lg border border-[#594140] bg-[#251B1A] px-4 py-3 text-xs text-[#B77B78]">
          <AlertCircle className="h-4 w-4" />
          {copy.marketUnavailable}
        </div>
      )}
      <div className="dashboard-card mt-7 flex flex-col gap-7 p-5 sm:p-6 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <span className="text-xs text-[#A09F9A]">{copy.netAssets}</span>
          {marketLoading && !market ? (
            <Skeleton className="mt-3 h-10 w-52" />
          ) : (
            <strong className="mt-3 block text-3xl font-semibold tracking-[-.045em] text-white md:text-4xl">
              {inCurrency(total, currency, rate)}
            </strong>
          )}
          <div className="mt-3 flex items-center gap-3">
            <span
              className={cn(
                "inline-flex items-center gap-1 text-sm font-medium",
                profit >= 0 ? "text-[#7FA68A]" : "text-[#B77B78]",
              )}
            >
              {profit >= 0 ? (
                <ArrowUpRight className="h-4 w-4" />
              ) : (
                <ArrowDownRight className="h-4 w-4" />
              )}
              {inCurrency(profit, currency, rate)}
            </span>
            <span
              className={cn(
                "rounded-md px-2 py-1 text-xs",
                profit >= 0
                  ? "bg-[#19221C] text-[#7FA68A]"
                  : "bg-[#251B1A] text-[#B77B78]",
              )}
            >
              {(profit / cost) * 100 >= 0 ? "+" : ""}
              {((profit / cost) * 100).toFixed(2)}%
            </span>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-3 text-xs text-[#686A6D]">
          <WalletCards className="h-4 w-4" />
          <span>{rows.length} {copy.assetsCount}</span>
          <span>·</span>
          <span>
            {marketTime
              ? dateDMY(new Date(marketTime * 1000).toISOString())
              : dateDMY(new Date().toISOString())}
          </span>
          <span className="inline-flex items-center gap-1.5 rounded-full border border-[#34443A] bg-[#172019] px-2 py-1 text-[10px] text-[#7FA68A]">
            <Database className="h-3 w-3" />
            {market ? copy.liveMarket : copy.savedSnapshot}
          </span>
        </div>
      </div>
      <div className="mt-6 grid gap-6 lg:grid-cols-[minmax(0,0.8fr)_minmax(0,1.2fr)]">
        <div className="dashboard-card overflow-hidden">
          <div className="border-b border-[#282B2F] px-5 py-4">
            <h2 className="text-[15px] font-medium">{copy.allocation}</h2>
          </div>
          <div className="grid items-center gap-4 p-5 sm:grid-cols-[190px_1fr]">
            <div className="relative h-48">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={rows}
                    dataKey="value"
                    nameKey="ticker"
                    innerRadius={58}
                    outerRadius={78}
                    paddingAngle={2}
                    stroke="none"
                  >
                    {rows.map((item) => (
                      <Cell key={item.ticker} fill={item.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    formatter={(value) =>
                      inCurrency(Number(value), currency, rate)
                    }
                    contentStyle={{
                      background: "#16181B",
                      border: "1px solid #34373A",
                      color: "white",
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
              <div className="pointer-events-none absolute inset-0 grid place-items-center text-center">
                <span className="text-lg font-semibold text-white">
                  {rows.length}
                  <small className="block text-[10px] font-normal text-[#686A6D]">
                    {copy.assetsCount}
                  </small>
                </span>
              </div>
            </div>
            <div className="grid gap-3">
              {rows.map((item) => (
                <div
                  className="grid grid-cols-[10px_1fr_auto] items-center gap-3 text-xs"
                  key={item.ticker}
                >
                  <i
                    className="h-2 w-2 rounded-full"
                    style={{ background: item.color }}
                  />
                  <span className="font-medium text-[#D0CFCA]">
                    {item.ticker}
                  </span>
                  <span className="font-mono text-[#A09F9A]">
                    {((item.value / total) * 100).toFixed(2)}%
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
        <div className="dashboard-card overflow-hidden">
          <div className="flex flex-col gap-3 border-b border-[#282B2F] px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
            <h2 className="text-[15px] font-medium">{copy.portfolioPerformance}</h2>
            <div className="flex gap-1">
              {periods.map((item) => (
                <button
                  key={item}
                  onClick={() => {
                    if (item !== period) {
                      setMarketLoading(true);
                      setPeriod(item);
                    }
                  }}
                  className={cn(
                    "rounded-md px-2 py-1 text-[10px] font-medium text-[#686A6D] transition hover:text-white",
                    period === item &&
                      "border border-[#393B3E] bg-[#1A1C1E] text-[#D7D4CC]",
                  )}
                >
                  {item}
                </button>
              ))}
            </div>
          </div>
          <div className="h-[270px] px-2 pb-3 pt-6 sm:px-5">
            {marketLoading ? (
              <div className="space-y-5 px-5 pt-8">
                <Skeleton className="h-5 w-28" />
                <Skeleton className="h-28 w-full" />
                <Skeleton className="h-3 w-3/4" />
              </div>
            ) : performance.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={performance}>
                  <CartesianGrid vertical={false} stroke="#282B2F" />
                  <XAxis
                    dataKey="label"
                    tickLine={false}
                    axisLine={false}
                    minTickGap={32}
                  />
                  <YAxis hide domain={["dataMin - 300", "dataMax + 200"]} />
                  <Tooltip
                    labelFormatter={(_, payload) =>
                      payload?.[0]?.payload?.timestamp
                        ? new Date(
                            payload[0].payload.timestamp * 1000,
                          ).toLocaleDateString()
                        : ""
                    }
                    formatter={(value) => [
                      inCurrency(Number(value), currency, rate),
                      "Portfolio",
                    ]}
                    contentStyle={{
                      background: "#16181B",
                      border: "1px solid #34373A",
                      color: "white",
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="value"
                    stroke="#D7D4CC"
                    strokeWidth={2}
                    fill="#D7D4CC"
                    fillOpacity={0.06}
                  />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="grid h-full place-items-center text-xs text-[#686A6D]">
                {copy.noMarketHistory}
              </div>
            )}
          </div>
        </div>
      </div>
      <div className="dashboard-card mt-6 overflow-hidden">
        <div className="flex items-center justify-between border-b border-[#282B2F] px-5 py-4">
          <h2 className="text-[15px] font-medium">{copy.positions}</h2>
          <span className="text-xs text-[#686A6D]">
            {currency} · {market?.provider ?? copy.savedSnapshot}
          </span>
        </div>
        <div className="muted-scroll overflow-x-auto">
          <table className="dashboard-table">
            <thead>
              <tr>
                <th>{copy.ticker}</th>
                <th className="numeric">{copy.quantity}</th>
                <th className="numeric">{copy.entryPrice}</th>
                <th className="numeric">{copy.currentPrice}</th>
                <th className="numeric">{copy.cost}</th>
                <th className="numeric">{copy.weight}</th>
                <th className="numeric">{copy.profit}</th>
                <th className="numeric">{copy.growth}</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((item) => (
                <tr key={item.ticker}>
                  <td>
                    <span className="inline-flex items-center gap-3">
                      <i className="grid h-7 w-7 place-items-center rounded-full border border-[#34373A] bg-[#16181B] text-[9px] font-semibold text-[#A09F9A]">
                        {item.ticker.slice(0, 1)}
                      </i>
                      <span>
                        <strong className="block font-medium text-white">
                          {item.ticker}
                        </strong>
                        <small
                          className={cn(
                            "mt-0.5 block text-[9px]",
                            item.live ? "text-[#7FA68A]" : "text-[#686A6D]",
                          )}
                        >
                          {item.live ? "LIVE" : "SNAPSHOT"}
                        </small>
                      </span>
                    </span>
                  </td>
                  <td className="numeric">{item.quantity}</td>
                  <td className="numeric">
                    {inCurrency(item.entry, currency, rate)}
                  </td>
                  <td className="numeric !text-[#E2E1DC]">
                    {inCurrency(item.price, currency, rate)}
                  </td>
                  <td className="numeric !text-[#E2E1DC]">
                    {inCurrency(item.value, currency, rate)}
                  </td>
                  <td className="numeric">
                    {((item.value / total) * 100).toFixed(2)}%
                  </td>
                  <td
                    className={cn(
                      "numeric",
                      item.profit >= 0 ? "positive" : "negative",
                    )}
                  >
                    {item.profit >= 0 ? "+" : ""}
                    {inCurrency(item.profit, currency, rate)}
                  </td>
                  <td
                    className={cn(
                      "numeric",
                      item.growth >= 0 ? "positive" : "negative",
                    )}
                  >
                    {item.growth >= 0 ? "+" : ""}
                    {item.growth.toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {!fx ? (
          <div className="border-t border-[#282B2F] px-5 py-3">
            <Skeleton className="h-3 w-52" />
          </div>
        ) : (
          <p className="border-t border-[#282B2F] px-5 py-3 text-right text-[10px] text-[#686A6D]">
            {copy.rateUpdated}: {dateDMY(fx.updatedAt)} ·{" "}
            <a
              className="hover:text-[#A09F9A]"
              href="https://www.exchangerate-api.com"
              target="_blank"
              rel="noreferrer"
            >
              {copy.ratesBy}
            </a>
          </p>
        )}
      </div>
    </section>
  );
}
