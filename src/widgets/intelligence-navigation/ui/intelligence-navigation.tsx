import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { cn } from "../../../shared/lib/cn";

const items = [
  ["/intelligence", "Обзор", "overview"],
  ["/intelligence/trends", "Тренды", "trends"],
  ["/intelligence/opportunities", "Возможности", "opportunities"],
  ["/intelligence/performance", "Результаты", "performance"],
] as const;

export function IntelligenceNavigation({ active }: { active: (typeof items)[number][2] }) {
  return (
    <aside>
      <Link href="/" className="mb-7 inline-flex items-center gap-2 text-xs text-[#686A6D] transition hover:text-[#D7D4CC]">
        <ArrowLeft className="h-3.5 w-3.5" /> FinScope
      </Link>
      <nav className="grid gap-1 text-sm" aria-label="Intelligence">
        {items.map(([href, label, key]) => (
          <Link
            key={key}
            href={href}
            className={cn(
              "rounded-lg px-3 py-2.5 text-[#686A6D] transition hover:text-[#D7D4CC]",
              active === key && "border border-[#303236] bg-[#16181B] font-medium text-[#F1F1EF]",
            )}
          >
            {label}
          </Link>
        ))}
      </nav>
    </aside>
  );
}
