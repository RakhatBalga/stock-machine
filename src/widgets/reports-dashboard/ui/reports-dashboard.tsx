"use client";
import { useMemo, useState } from "react";
import { ExternalLink, FileText } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { CompanyData } from "../../../entities/company/model/types";
import type { Dictionary } from "../../../shared/config/i18n";
import { dateDMY, money } from "../../../shared/lib/format";
import { Button } from "../../../shared/ui/button";
import { CardTitle, Term } from "../../../shared/ui/dashboard";
import { cn } from "../../../shared/lib/cn";

function trendExpectation(
  previous: number | null | undefined,
  twoQuartersBack: number | null | undefined,
) {
  if (previous === null || previous === undefined) return null;
  if (twoQuartersBack === null || twoQuartersBack === undefined) return null;

  return previous + (previous - twoQuartersBack) * 0.5;
}

export function ReportsDashboard({
  data,
  copy,
}: {
  data: CompanyData;
  copy: Dictionary;
}) {
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const selected = useMemo(
    () =>
      data.quarters.find((item) => item.id === selectedId) ?? data.quarters[0],
    [data.quarters, selectedId],
  );
  const selectedIndex = selected
    ? data.quarters.findIndex((item) => item.id === selected.id)
    : -1;
  const previous =
    selectedIndex >= 0 ? data.quarters[selectedIndex + 1] : undefined;
  const twoQuartersBack =
    selectedIndex >= 0 ? data.quarters[selectedIndex + 2] : undefined;
  const rawComparison = selected
    ? [
        {
          metric: copy.revenue,
          current: selected.revenue,
          previous: previous?.revenue ?? null,
          expected: trendExpectation(
            previous?.revenue,
            twoQuartersBack?.revenue,
          ),
        },
        {
          metric: copy.netIncome,
          current: selected.netIncome,
          previous: previous?.netIncome ?? null,
          expected: trendExpectation(
            previous?.netIncome,
            twoQuartersBack?.netIncome,
          ),
        },
        {
          metric: copy.assets,
          current: selected.assets,
          previous: previous?.assets ?? null,
          expected: trendExpectation(previous?.assets, twoQuartersBack?.assets),
        },
        {
          metric: copy.cash,
          current: selected.cash,
          previous: previous?.cash ?? null,
          expected: trendExpectation(previous?.cash, twoQuartersBack?.cash),
        },
      ]
    : [];
  const comparison = rawComparison.map((item) => {
    const values = [item.current, item.previous, item.expected].filter(
      (value): value is number => value !== null,
    );
    const localMaximum = Math.max(...values.map((value) => Math.abs(value)), 1);
    const normalize = (value: number | null) =>
      value === null ? null : (value / localMaximum) * 100;

    return {
      metric: item.metric,
      current: normalize(item.current),
      previous: normalize(item.previous),
      expected: normalize(item.expected),
      currentRaw: item.current,
      previousRaw: item.previous,
      expectedRaw: item.expected,
    };
  });
  const hasNegativeComparison = comparison.some((item) =>
    [item.current, item.previous, item.expected].some(
      (value) => value !== null && value < 0,
    ),
  );
  const isForeignIssuer = data.filings.some((filing) =>
    ["20-F", "20-F/A", "6-K"].includes(filing.form),
  );
  const annualFinancials = data.financials.map((item, index, items) => {
    const previousRevenue = items[index - 1]?.revenue;
    const earlierRevenue = items[index - 2]?.revenue;
    const expectedRevenue =
      previousRevenue === null || previousRevenue === undefined
        ? item.revenue
        : earlierRevenue === null || earlierRevenue === undefined
          ? previousRevenue
          : trendExpectation(previousRevenue, earlierRevenue);

    return { ...item, expectedRevenue };
  });
  return (
    <section className="dashboard-container py-6 md:py-8">
      {data.quarters.length ? (
        <>
          <div
            className="muted-scroll flex gap-2 overflow-x-auto pb-2"
            role="tablist"
            aria-label={copy.reportsTitle}
          >
            {data.quarters.map((item) => (
              <Button
                key={item.id}
                className={cn(
                  "min-w-[112px] rounded-lg border border-[#282B2F] bg-[#0F1012] px-4 py-3 text-left transition hover:border-[#3A3D40]",
                  selected?.id === item.id && "border-[#46443F] bg-[#1A1B1B]",
                )}
                onClick={() => setSelectedId(item.id)}
              >
                <strong
                  className={cn(
                    "block text-sm font-medium",
                    selected?.id === item.id ? "text-white" : "text-[#A09F9A]",
                  )}
                >
                  {item.period} {item.fiscalYear}
                </strong>
                <small className="mt-1 block text-[10px] text-[#686A6D]">
                  {dateDMY(item.end)}
                </small>
              </Button>
            ))}
          </div>
          {selected && (
            <>
              <div className="dashboard-card mt-4 flex flex-col gap-5 p-5 lg:flex-row lg:items-center lg:justify-between">
                <div className="flex flex-wrap items-center gap-x-8 gap-y-4">
                  <span className="grid h-10 min-w-14 place-items-center rounded-lg border border-[#34373A] bg-[#16181B] px-2 text-xs font-semibold text-[#D7D4CC]">
                    <Term title="Quarterly or annual report filed with the SEC">
                      {selected.form}
                    </Term>
                  </span>
                  <span>
                    <small className="block text-[10px] uppercase tracking-wide text-[#686A6D]">
                      {copy.reportingPeriod}
                    </small>
                    <strong className="mt-1 block text-xs font-medium text-[#D7D4CC]">
                      {dateDMY(selected.start)} — {dateDMY(selected.end)}
                    </strong>
                  </span>
                  <span>
                    <small className="block text-[10px] uppercase tracking-wide text-[#686A6D]">
                      {copy.filed}
                    </small>
                    <strong className="mt-1 block text-xs font-medium text-[#D7D4CC]">
                      {dateDMY(selected.filed)}
                    </strong>
                  </span>
                </div>
                <a
                  href={selected.filingUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center justify-center gap-2 rounded-lg border border-[#34373A] bg-[#16181B] px-3.5 py-2.5 text-xs font-medium text-[#D7D4CC] transition hover:border-[#4A4D50] hover:bg-[#1C1E20]"
                >
                  {copy.openReport}
                  <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </div>
              <div className="mt-4 grid grid-cols-2 gap-3 lg:grid-cols-4">
                {comparison.map(
                  ({ metric, current, previous: previousValue }) => {
                    const delta =
                      current !== null && previousValue
                        ? ((current - previousValue) /
                            Math.abs(previousValue)) *
                          100
                        : null;
                    return (
                      <div className="dashboard-card p-4 md:p-5" key={metric}>
                        <span className="text-xs text-[#A09F9A]">{metric}</span>
                        <strong className="mt-4 block text-xl font-semibold tracking-[-.035em] text-white md:text-2xl">
                          {money(current, true)}
                        </strong>
                        <small
                          className={cn(
                            "mt-1 block text-[10px]",
                            delta === null
                              ? "text-[#686A6D]"
                              : delta >= 0
                                ? "text-[#7FA68A]"
                                : "text-[#B77B78]",
                          )}
                        >
                          {delta === null
                            ? "USD · XBRL"
                            : `${delta >= 0 ? "+" : ""}${delta.toFixed(1)}% vs ${previous?.period ?? "prior"}`}
                        </small>
                      </div>
                    );
                  },
                )}
              </div>
              <div className="dashboard-card mt-6 overflow-hidden">
                <CardTitle
                  aside={
                    <span className="flex items-center gap-4 text-[10px] text-[#686A6D]">
                      <i className="inline-flex items-center gap-1.5">
                        <b className="h-2 w-2 rounded-sm bg-[#D7D4CC]" />
                        {selected.period} {selected.fiscalYear}
                      </i>
                      {previous && (
                        <i className="inline-flex items-center gap-1.5">
                          <b className="h-2 w-2 rounded-sm bg-[#777B80]" />
                          {previous.period} {previous.fiscalYear}
                        </i>
                      )}
                      {twoQuartersBack && (
                        <i className="inline-flex items-center gap-1.5">
                          <b className="h-2 w-2 rounded-sm bg-[#B5AA92]" />
                          {copy.expectation}
                        </i>
                      )}
                    </span>
                  }
                >
                  {copy.reportSnapshot} · {selected.form}
                </CardTitle>
                <div className="h-[300px] px-2 pb-4 pt-6 sm:px-5">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={comparison} barGap={4}>
                      <CartesianGrid vertical={false} stroke="#282B2F" />
                      <XAxis
                        dataKey="metric"
                        tickLine={false}
                        axisLine={false}
                      />
                      <YAxis
                        hide
                        domain={hasNegativeComparison ? [-110, 110] : [0, 110]}
                      />
                      <Tooltip
                        cursor={{ fill: "rgba(255,255,255,.018)" }}
                        formatter={(_, name, item) => {
                          const rawKey = `${String(item.dataKey)}Raw`;
                          const rawValue = (
                            item.payload as Record<string, number | null>
                          )[rawKey];
                          return [money(rawValue, true), name];
                        }}
                        contentStyle={{
                          background: "#16181B",
                          border: "1px solid #34373A",
                          color: "#F1F1EF",
                        }}
                      />
                      <Bar
                        dataKey="current"
                        name={`${selected.period} ${selected.fiscalYear}`}
                        fill="#D7D4CC"
                        radius={[4, 4, 0, 0]}
                      />
                      <Bar
                        dataKey="previous"
                        name={
                          previous
                            ? `${previous.period} ${previous.fiscalYear}`
                            : "Previous"
                        }
                        fill="#777B80"
                        radius={[4, 4, 0, 0]}
                      />
                      <Bar
                        dataKey="expected"
                        name={copy.expectation}
                        fill="#B5AA92"
                        radius={[4, 4, 0, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
                <p className="border-t border-[#282B2F] px-5 py-3 text-[10px] text-[#686A6D]">
                  {copy.expectationMethod}
                </p>
              </div>
            </>
          )}
        </>
      ) : (
        <div className="dashboard-card flex items-start gap-3 p-5">
          <FileText className="mt-0.5 h-4 w-4 shrink-0 text-[#686A6D]" />
          <div>
            <p className="text-sm font-medium text-[#D7D4CC]">
              {isForeignIssuer ? copy.foreignIssuerReports : copy.noReports}
            </p>
            {isForeignIssuer && (
              <p className="mt-1 max-w-3xl text-xs leading-5 text-[#686A6D]">
                {copy.foreignIssuerHint}
              </p>
            )}
          </div>
        </div>
      )}
      {data.financials.length > 0 && (
        <div className="dashboard-card mt-6 overflow-hidden">
          <CardTitle
            aside={
              <span className="text-[10px] uppercase tracking-wide text-[#686A6D]">
                {isForeignIssuer ? copy.annualFacts20F : copy.annualFacts}
              </span>
            }
          >
            {copy.annualTrend}
          </CardTitle>
          <div className="flex flex-wrap items-center gap-x-5 gap-y-2 px-5 pt-4 text-[10px] text-[#686A6D]">
            <span className="inline-flex items-center gap-1.5">
              <i className="h-2 w-2 rounded-sm bg-[#D7D4CC]" />
              {copy.revenue}
            </span>
            <span className="inline-flex items-center gap-1.5">
              <i className="h-2 w-2 rounded-sm bg-[#777B80]" />
              {copy.netIncome}
            </span>
            <span className="inline-flex items-center gap-1.5">
              <i className="h-2 w-2 rounded-sm bg-[#B5AA92]" />
              {copy.annualExpectation}
            </span>
          </div>
          <div className="h-[300px] px-2 pb-4 pt-4 sm:px-5">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={annualFinancials} barGap={4}>
                <CartesianGrid vertical={false} stroke="#282B2F" />
                <XAxis dataKey="year" tickLine={false} axisLine={false} />
                <YAxis
                  tickFormatter={(value) => money(value, true)}
                  tickLine={false}
                  axisLine={false}
                  width={62}
                />
                <Tooltip
                  cursor={{ fill: "rgba(255,255,255,.018)" }}
                  formatter={(value) => money(Number(value), true)}
                  contentStyle={{
                    background: "#16181B",
                    border: "1px solid #34373A",
                    color: "#F1F1EF",
                  }}
                />
                <Bar
                  dataKey="revenue"
                  name={copy.revenue}
                  fill="#D7D4CC"
                  radius={[4, 4, 0, 0]}
                />
                <Bar
                  dataKey="netIncome"
                  name={copy.netIncome}
                  fill="#777B80"
                  radius={[4, 4, 0, 0]}
                />
                <Bar
                  dataKey="expectedRevenue"
                  name={copy.annualExpectation}
                  fill="#B5AA92"
                  radius={[4, 4, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <p className="border-t border-[#282B2F] px-5 py-3 text-[10px] text-[#686A6D]">
            {copy.annualExpectationMethod}
          </p>
        </div>
      )}
    </section>
  );
}
