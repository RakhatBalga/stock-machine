import Link from "next/link";
import type { ReactNode } from "react";
import { IntelligenceNavigation } from "./intelligence-navigation";

export function IntelligencePageShell({
  active,
  children,
}: {
  active: "overview" | "trends" | "opportunities" | "performance";
  children: ReactNode;
}) {
  return (
    <main className="min-h-screen bg-[#0B0C0D] text-[#F1F1EF]">
      <header className="sticky top-0 z-50 border-b border-[#282B2F] bg-[#0F1012]/95 backdrop-blur-xl">
        <div className="dashboard-container flex h-16 items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5">
            <span className="grid h-7 w-7 place-items-center rounded-md bg-[#B5AA92] text-[10px] font-bold text-[#0B0C0D]">FS</span>
            <span className="text-sm font-semibold">FinScope</span>
          </Link>
          <span className="flex items-center gap-2 text-[9px] uppercase tracking-wide text-[#686A6D]">
            <i className="h-1.5 w-1.5 rounded-full bg-[#7FA68A]" /> Intelligence · live sources
          </span>
        </div>
      </header>
      <div className="dashboard-container grid gap-8 py-8 lg:grid-cols-[190px_minmax(0,1fr)]">
        <IntelligenceNavigation active={active} />
        <section className="min-w-0">{children}</section>
      </div>
    </main>
  );
}
