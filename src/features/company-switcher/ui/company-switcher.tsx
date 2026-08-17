"use client";
import { useEffect, useState } from "react";
import { Pin, PinOff, Search } from "lucide-react";
import {
  companies,
  type FeaturedTicker,
  type Ticker,
} from "../../../entities/company/model/catalog";
import type { CompanySearchResult } from "../../../entities/company/model/types";
import { searchCompanies } from "../../../shared/api/company";
import { cn } from "../../../shared/lib/cn";
import type { Dictionary } from "../../../shared/config/i18n";

export function CompanySwitcher({
  value,
  onChange,
  copy,
}: {
  value: Ticker;
  onChange: (ticker: Ticker) => void;
  copy: Dictionary;
}) {
  const [query, setQuery] = useState(""),
    [results, setResults] = useState<CompanySearchResult[]>([]),
    [loading, setLoading] = useState(false),
    [open, setOpen] = useState(false),
    [pinned, setPinned] = useState<string[]>(
      Object.keys(companies) as FeaturedTicker[],
    ),
    [pinsLoaded, setPinsLoaded] = useState(false);
  useEffect(() => {
    const timeout = window.setTimeout(() => {
      try {
        const stored = window.localStorage.getItem("finscope:pinned-tickers");
        if (stored) {
          const parsed = JSON.parse(stored);
          if (Array.isArray(parsed)) {
            setPinned(
              parsed.filter(
                (ticker): ticker is string =>
                  typeof ticker === "string" && ticker.trim().length > 0,
              ),
            );
          }
        }
      } catch {
        // Keep the default watchlist when browser storage is unavailable.
      } finally {
        setPinsLoaded(true);
      }
    }, 0);
    return () => window.clearTimeout(timeout);
  }, []);
  useEffect(() => {
    if (!pinsLoaded) return;
    window.localStorage.setItem(
      "finscope:pinned-tickers",
      JSON.stringify(pinned),
    );
  }, [pinned, pinsLoaded]);
  useEffect(() => {
    const normalized = query.trim();
    if (!normalized) return;
    const controller = new AbortController();
    const timeout = window.setTimeout(async () => {
      setLoading(true);
      try {
        setResults(await searchCompanies(normalized, controller.signal));
        setOpen(true);
      } catch {
        setResults([]);
      } finally {
        setLoading(false);
      }
    }, 280);
    return () => {
      window.clearTimeout(timeout);
      controller.abort();
    };
  }, [query]);
  const choose = (ticker: string, pin = false) => {
    if (pin) {
      setPinned((current) =>
        current.includes(ticker) ? current : [...current, ticker],
      );
    }
    onChange(ticker);
    setQuery("");
    setResults([]);
    setOpen(false);
  };
  const unpin = (ticker: string) => {
    setPinned((current) => current.filter((item) => item !== ticker));
  };
  return (
    <div className="flex max-w-full flex-col items-stretch gap-3 sm:flex-row sm:items-center">
      <div
        className="flex max-w-full items-center gap-3 overflow-x-auto pr-1"
        role="group"
        aria-label={copy.pinnedStocks}
      >
        <span className="inline-flex shrink-0 items-center gap-1.5 text-[9px] font-medium uppercase tracking-[0.12em] text-[#686A6D]">
          <Pin className="h-3 w-3" />
          {copy.pinnedStocks}
        </span>
        <span className="h-4 w-px shrink-0 bg-[#282B2F]" aria-hidden="true" />
        {pinned.map((ticker) => {
          const active = value === ticker;
          return (
            <span
              key={ticker}
              className="group inline-flex shrink-0 items-center"
            >
              <button
                aria-pressed={active}
                className={cn(
                  "relative px-1.5 py-2 text-xs font-medium tracking-wide text-[#858681] transition-colors hover:text-[#D7D4CC] focus-visible:rounded-sm",
                  active && "text-[#F1F1EF]",
                )}
                onClick={() => choose(ticker)}
              >
                {ticker}
                {active && (
                  <span
                    className="absolute inset-x-1.5 -bottom-px h-px bg-[#B5AA92]"
                    aria-hidden="true"
                  />
                )}
              </button>
              <button
                type="button"
                aria-label={`${copy.unpinTicker} ${ticker}`}
                title={`${copy.unpinTicker} ${ticker}`}
                onClick={() => unpin(ticker)}
                className="ml-0.5 grid h-5 w-5 place-items-center rounded-full text-[#55575A] transition hover:bg-[#1A1C1E] hover:text-[#A09F9A] focus-visible:outline-offset-0"
              >
                <PinOff className="h-3 w-3" />
              </button>
            </span>
          );
        })}
        {!pinned.length && (
          <span className="text-[10px] text-[#686A6D]">
            {copy.noPinnedStocks}
          </span>
        )}
      </div>
      <div className="relative">
        <div className="flex h-[38px] min-w-[220px] items-center overflow-hidden rounded-lg border border-[#282B2F] bg-[#0F1012] px-3">
          <Search className="h-3.5 w-3.5 shrink-0 text-[#686A6D]" />
          <input
            value={query}
            onFocus={() => results.length && setOpen(true)}
            onChange={(event) => {
              const next = event.target.value;
              setQuery(next);
              if (!next.trim()) {
                setResults([]);
                setOpen(false);
              }
            }}
            placeholder={copy.companySearch}
            aria-label={copy.companySearch}
            className="company-search-input min-w-0 flex-1 px-2 text-xs text-[#F1F1EF] placeholder:text-[#686A6D]"
          />
          <span className="shrink-0 text-[9px] text-[#686A6D]">
            {loading ? "…" : "Yahoo Finance"}
          </span>
        </div>
        {open && (
          <div className="absolute right-0 top-[44px] z-40 w-full min-w-[330px] overflow-hidden rounded-xl border border-[#282B2F] bg-[#121416] shadow-2xl shadow-black/40">
            {results.length ? (
              results.map((item) => (
                <button
                  key={`${item.ticker}-${item.exchange}`}
                  onMouseDown={(event) => event.preventDefault()}
                  onClick={() => choose(item.ticker, true)}
                  className="flex w-full items-center justify-between gap-4 border-b border-[#282B2F] px-3 py-3 text-left last:border-0 hover:bg-[#16181B]"
                >
                  <span className="min-w-0">
                    <strong className="block text-xs font-medium text-[#F1F1EF]">
                      {item.ticker}{" "}
                      <small className="ml-1 font-normal text-[#686A6D]">
                        {item.exchange}
                      </small>
                    </strong>
                    <span className="mt-1 block truncate text-[11px] text-[#A09F9A]">
                      {item.name}
                    </span>
                  </span>
                  <span className="flex max-w-32 items-center gap-2 text-[#686A6D]">
                    <span className="truncate text-[9px]">{item.industry}</span>
                    <Pin className="h-3 w-3 shrink-0" aria-hidden="true" />
                  </span>
                </button>
              ))
            ) : (
              <p className="px-3 py-4 text-xs text-[#686A6D]">
                {copy.noCompanies}
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
