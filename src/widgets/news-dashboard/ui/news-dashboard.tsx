"use client";
import { FormEvent, useEffect, useState } from "react";
import { ArrowUpRight, Newspaper, Search } from "lucide-react";
import type { NewsItem } from "../../../entities/company/model/types";
import type { Dictionary } from "../../../shared/config/i18n";
import { loadCompanyNews } from "../../../shared/api/company";
import { dateDMY } from "../../../shared/lib/format";
import { Button } from "../../../shared/ui/button";
import { PageTitle, Skeleton } from "../../../shared/ui/dashboard";
import { cn } from "../../../shared/lib/cn";

export function NewsDashboard({initialTicker,copy}:{initialTicker:string;copy:Dictionary}) {
  const [query,setQuery]=useState(initialTicker),[activeTicker,setActiveTicker]=useState(initialTicker),[items,setItems]=useState<NewsItem[]>([]),[loading,setLoading]=useState(true),[error,setError]=useState(false);
  useEffect(()=>{const controller=new AbortController();loadCompanyNews(initialTicker,controller.signal).then(setItems).catch(()=>{setItems([]);setError(true);}).finally(()=>setLoading(false));return()=>controller.abort();},[initialTicker]);
  const search=async(event:FormEvent)=>{event.preventDefault();const ticker=query.trim().toUpperCase();if(!ticker)return;setLoading(true);setError(false);setActiveTicker(ticker);try{setItems(await loadCompanyNews(ticker));}catch{setItems([]);setError(true);}finally{setLoading(false);}};
  return <section className="dashboard-container py-9 md:py-12"><PageTitle title={copy.newsTitle} description={copy.newsHint}/>
    <form onSubmit={search} className="mt-7 flex max-w-2xl items-center rounded-xl border border-[#282B2F] bg-[#121416] p-1.5 focus-within:border-[#44474A]"><Search className="ml-2.5 h-4 w-4 shrink-0 text-[#686A6D]"/><input value={query} onChange={(event)=>setQuery(event.target.value.toUpperCase())} placeholder={copy.tickerPlaceholder} aria-label="Ticker" className="min-w-0 flex-1 bg-transparent px-3 py-2 text-sm uppercase text-white outline-none placeholder:normal-case placeholder:text-[#686A6D]"/><span className="hidden border-r border-[#282B2F] pr-3 text-[10px] text-[#686A6D] sm:block">Enter</span><Button type="submit" className="ml-3 rounded-lg bg-[#B5AA92] px-4 py-2 text-xs font-medium text-[#0B0C0D] transition hover:bg-[#C1B7A0]">{loading?"…":copy.search}</Button></form>
    {error&&!items.length&&<div className="mt-5 max-w-2xl rounded-lg border border-[#553C3A] bg-[#251B1A] px-4 py-3 text-xs text-[#B77B78]">Unable to load data. Try again.</div>}
    <div className="dashboard-card mt-8 overflow-hidden"><div className="flex items-center justify-between border-b border-[#282B2F] px-5 py-4"><h2 className="text-[15px] font-medium">{copy.latestNews} {activeTicker}</h2><span className="text-xs text-[#686A6D]">{items.length} results</span></div>
      {loading?<div className="space-y-0">{Array.from({length:5}).map((_,index)=><div key={index} className="border-b border-[#282B2F] px-5 py-5"><Skeleton className="h-3 w-20"/><Skeleton className="mt-3 h-4 w-4/5"/><Skeleton className="mt-3 h-3 w-28"/></div>)}</div>:items.map((item,index)=>{const mainSource=item.sources?.[0];const url=mainSource?.url||"#";const sourceLabel=item.sourceCount>1?`${item.sourceCount} SOURCES`:mainSource?.source||"NEWS";return <a href={url} target="_blank" rel="noreferrer" key={`${url}-${index}`} className="group flex items-start gap-4 border-b border-[#282B2F] px-5 py-5 transition last:border-b-0 hover:bg-white/[.018]"><span className="mt-0.5 hidden w-7 font-mono text-[10px] text-[#686A6D] sm:block">{String(index+1).padStart(2,"0")}</span><div className="min-w-0 flex-1"><span className="text-[10px] font-medium uppercase tracking-[.06em] text-[#777B80]">{sourceLabel}</span><strong className="mt-2 block max-w-4xl text-sm font-medium leading-6 text-[#D7D4CC] transition group-hover:text-[#F1F1EF] md:text-[15px]">{item.title}</strong><small className="mt-2 block text-xs text-[#686A6D]">{dateDMY(item.publishedAt)}</small></div><span className="mt-1 flex shrink-0 items-center gap-3"><i title={item.sentiment} aria-label={item.sentiment} className={cn("h-2.5 w-2.5 rounded-full border",item.sentiment==="positive"&&"border-[#7FA68A] bg-[#7FA68A]",item.sentiment==="negative"&&"border-[#B77B78] bg-[#B77B78]",item.sentiment==="neutral"&&"border-[#686A6D] bg-transparent")}/><ArrowUpRight className="h-4 w-4 text-[#686A6D] transition group-hover:text-[#B5AA92]"/></span></a>;})}
      {!loading&&!items.length&&<div className="grid min-h-60 place-items-center px-6 text-center"><div><Newspaper className="mx-auto h-5 w-5 text-[#686A6D]"/><p className="mt-3 text-sm text-[#A09F9A]">{copy.noNews}</p></div></div>}
    </div>
  </section>;
}
