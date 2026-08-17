import type { Language } from "../../../shared/config/i18n";
import { Button } from "../../../shared/ui/button";
import { cn } from "../../../shared/lib/cn";

export function LanguageSwitcher({ value,onChange }:{value:Language;onChange:(language:Language)=>void}) {
  return <div className="flex items-center rounded-lg border border-[#282B2F] bg-[#0B0C0D] p-0.5" role="group" aria-label="Language">{(["kaz","rus","eng"] as const).map((language)=><Button key={language} className={cn("rounded-md px-2 py-1.5 text-[10px] font-semibold uppercase text-[#686A6D] transition hover:text-white",value===language&&"border border-[#393B3E] bg-[#1A1C1E] text-[#F1F1EF]")} onClick={()=>onChange(language)}>{language}</Button>)}</div>;
}
