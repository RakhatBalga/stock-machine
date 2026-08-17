import type { ReactNode } from "react";
import { Info } from "lucide-react";
import { cn } from "../lib/cn";

export function PageTitle({ title, description, action }:{ title:string; description:string; action?:ReactNode }) {
  return <div className="flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
    <div><h1 className="text-2xl font-semibold tracking-[-0.035em] text-[#F1F1EF] md:text-3xl">{title}</h1><p className="mt-2 max-w-2xl text-sm leading-6 text-[#A09F9A]">{description}</p></div>
    {action}
  </div>;
}

export function CardTitle({ children, aside }:{ children:ReactNode; aside?:ReactNode }) {
  return <div className="flex items-center justify-between gap-4 border-b border-[#282B2F] px-5 py-4"><h2 className="text-[15px] font-medium text-[#F1F1EF]">{children}</h2>{aside}</div>;
}

export function Term({ children, title }:{ children:ReactNode; title:string }) {
  return <span className="inline-flex items-center gap-1.5" title={title}>{children}<Info aria-hidden="true" className="h-3.5 w-3.5 text-[#686A6D]"/></span>;
}

export function Skeleton({ className }:{ className?:string }) {
  return <span aria-hidden="true" className={cn("block animate-pulse rounded-md bg-white/[0.055]",className)}/>;
}

export const segmentedClass = "inline-flex items-center gap-1 rounded-lg border border-[#282B2F] bg-[#0F1012] p-1";
export const segmentClass = "rounded-md px-3 py-1.5 text-xs font-medium text-[#A09F9A] transition hover:text-[#F1F1EF]";
export const activeSegmentClass = "border border-[#393B3E] bg-[#1A1C1E] text-[#F1F1EF]";
