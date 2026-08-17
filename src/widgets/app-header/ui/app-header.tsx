"use client";
import { useState } from "react";
import { CircleUserRound, Menu, X } from "lucide-react";
import { LanguageSwitcher } from "../../../features/language-switcher/ui/language-switcher";
import type { AppTab, Dictionary, Language } from "../../../shared/config/i18n";
import { Button } from "../../../shared/ui/button";
import { cn } from "../../../shared/lib/cn";

export function AppHeader({
  tab,
  onTabChange,
  language,
  onLanguageChange,
  copy,
}: {
  tab: AppTab;
  onTabChange: (tab: AppTab) => void;
  language: Language;
  onLanguageChange: (language: Language) => void;
  copy: Dictionary;
}) {
  const [open, setOpen] = useState(false);
  const select = (item: AppTab) => {
    onTabChange(item);
    setOpen(false);
    window.scrollTo({ top: 0, behavior: "smooth" });
  };
  return (
    <header className="sticky top-0 z-50 border-b border-[#282B2F] bg-[#0F1012]/95 backdrop-blur-xl">
      <div className="dashboard-container flex h-16 items-center justify-between gap-6">
        <button
          className="flex shrink-0 items-center gap-2.5 text-left"
          onClick={() => select("insiders")}
          aria-label="FinScope home"
        >
          <span className="grid h-7 w-7 place-items-center rounded-md bg-[#B5AA92] text-[10px] font-bold text-[#0B0C0D]">
            FS
          </span>
          <span className="text-sm font-semibold tracking-[-.02em] text-white">
            FinScope
          </span>
        </button>
        <nav
          className="hidden h-full items-center gap-7 md:flex"
          aria-label="Primary navigation"
        >
          {(Object.keys(copy.nav) as AppTab[]).map((item) => (
            <Button
              key={item}
              className={cn(
                "relative h-full border-0 bg-transparent px-0 text-sm font-medium text-[#81817E] transition hover:text-[#F1F1EF]",
                tab === item &&
                  "text-[#F1F1EF] after:absolute after:inset-x-0 after:bottom-0 after:h-px after:bg-[#B5AA92]",
              )}
              onClick={() => select(item)}
            >
              {copy.nav[item]}
            </Button>
          ))}
          <a
            href="/intelligence"
            className="text-sm font-medium text-[#81817E] transition hover:text-[#F1F1EF]"
          >
            Intelligence
          </a>
        </nav>
        <div className="flex items-center gap-2">
          <LanguageSwitcher value={language} onChange={onLanguageChange} />
          <button
            className="hidden h-9 w-9 place-items-center rounded-lg border border-[#282B2F] text-[#A09F9A] transition hover:bg-white/[.03] hover:text-white sm:grid"
            aria-label="Profile"
          >
            <CircleUserRound className="h-4 w-4" />
          </button>
          <button
            className="grid h-9 w-9 place-items-center rounded-lg border border-[#282B2F] text-[#A09F9A] md:hidden"
            onClick={() => setOpen(!open)}
            aria-label="Toggle navigation"
          >
            {open ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
          </button>
        </div>
      </div>
      {open && (
        <nav
          className="dashboard-container grid gap-1 border-t border-[#282B2F] py-3 md:hidden"
          aria-label="Mobile navigation"
        >
          {(Object.keys(copy.nav) as AppTab[]).map((item) => (
            <Button
              key={item}
              className={cn(
                "rounded-lg px-3 py-2.5 text-left text-sm text-[#A09F9A]",
                tab === item && "bg-[#16181B] text-white",
              )}
              onClick={() => select(item)}
            >
              {copy.nav[item]}
            </Button>
          ))}
          <a
            href="/intelligence"
            className="rounded-lg px-3 py-2.5 text-sm text-[#A09F9A]"
          >
            Intelligence
          </a>
        </nav>
      )}
    </header>
  );
}
