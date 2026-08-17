import { Building2, CalendarClock, Landmark } from "lucide-react";
import type { Ticker } from "../../../entities/company/model/catalog";
import type { CompanyData } from "../../../entities/company/model/types";
import { CompanySwitcher } from "../../../features/company-switcher/ui/company-switcher";
import type { Dictionary } from "../../../shared/config/i18n";
import { dateDMY } from "../../../shared/lib/format";
import { PageTitle, Skeleton, Term } from "../../../shared/ui/dashboard";

export function CompanyOverview({ data, ticker, loading, onTickerChange, copy, variant }:{ data:CompanyData; ticker:Ticker; loading:boolean; onTickerChange:(ticker:Ticker)=>void;copy:Dictionary;variant:"insiders"|"reports" }) {
  return <section className="dashboard-container pt-9 md:pt-12">
    <PageTitle title={variant==="insiders"?copy.insiderActivity:copy.reportsTitle} description={variant==="insiders"?copy.insidersDescription:copy.reportsDescription} action={<CompanySwitcher value={ticker} onChange={onTickerChange} copy={copy}/>}/>
    <div className="dashboard-card mt-7 flex flex-col gap-5 p-5 lg:flex-row lg:items-center lg:justify-between">
      <div className="min-w-0"><p className="truncate text-base font-medium text-[#F1F1EF]">{data.name}</p><p className="mt-1 text-sm text-[#A09F9A]">{data.industry}</p></div>
      {loading?<div className="flex w-full max-w-xl gap-4"><Skeleton className="h-10 flex-1"/><Skeleton className="h-10 flex-1"/><Skeleton className="h-10 flex-1"/></div>:<div className="flex flex-wrap items-center gap-x-7 gap-y-4 text-xs text-[#A09F9A]">
        <span className="flex items-center gap-2"><Landmark className="h-4 w-4 text-[#686A6D]"/><span><small className="block text-[10px] uppercase tracking-wide text-[#686A6D]">Exchange</small><b className="mt-1 block font-medium text-[#D7D4CC]">{data.exchange}</b></span></span>
        <span className="flex items-center gap-2"><Building2 className="h-4 w-4 text-[#686A6D]"/><span><small className="block text-[10px] uppercase tracking-wide text-[#686A6D]"><Term title="Central Index Key — unique SEC company identifier">CIK</Term></small><b className="mt-1 block font-mono font-medium text-[#D7D4CC]">{data.cik.padStart(10,"0")}</b></span></span>
        <span className="flex items-center gap-2"><CalendarClock className="h-4 w-4 text-[#686A6D]"/><span><small className="block text-[10px] uppercase tracking-wide text-[#686A6D]">{copy.updated}</small><b className="mt-1 block font-medium text-[#D7D4CC]">{dateDMY(data.updatedAt)}</b></span></span>
        <span className="inline-flex items-center gap-2 rounded-full border border-[#34443A] bg-[#172019] px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wide text-[#7FA68A]"><i className="h-1.5 w-1.5 rounded-full bg-[#7FA68A]"/>{data.source==="live"?copy.live:copy.offline}</span>
      </div>}
    </div>
  </section>;
}
