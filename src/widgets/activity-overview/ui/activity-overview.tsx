import { ArrowDownRight, ArrowUpRight, FileText, Landmark, Radio } from "lucide-react";
import type { Transaction } from "../../../entities/company/model/types";
import { money } from "../../../shared/lib/format";
import type { Dictionary } from "../../../shared/config/i18n";

export function ActivityOverview({ transactions,copy }:{ transactions:Transaction[];copy:Dictionary }) {
  const buys=transactions.filter(x=>x.type==="BUY").length, sells=transactions.filter(x=>x.type==="SELL").length, total=transactions.reduce((sum,x)=>sum+(x.value??0),0);
  const signal=sells>=3?copy.clusterSelling:buys>sells?copy.confidenceSignal:copy.routineActivity;
  const metrics=[
    {label:copy.form4,value:String(transactions.length).padStart(2,"0"),note:copy.recentFilings,icon:FileText,color:"text-[#A09F9A]"},
    {label:copy.buySell,value:String(buys),note:"BUY",icon:ArrowUpRight,color:"text-[#7FA68A]"},
    {label:copy.reportedEvents,value:String(sells),note:"SELL",icon:ArrowDownRight,color:"text-[#B77B78]"},
    {label:copy.disclosedValue,value:money(total,true),note:copy.pricedTransactions,icon:Landmark,color:"text-[#A09F9A]"},
  ];
  return <section className="dashboard-container pt-6">
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
      {metrics.map(({label,value,note,icon:Icon,color})=><div className="dashboard-card min-h-32 p-4" key={label}><div className="flex items-center justify-between"><span className="text-xs text-[#A09F9A]">{label}</span><Icon className={`h-4 w-4 ${color}`}/></div><strong className="mt-5 block text-2xl font-semibold tracking-[-.035em] text-[#F1F1EF]">{value}</strong><small className={`mt-1 block text-[11px] ${color}`}>{note}</small></div>)}
      <div className="dashboard-card col-span-2 min-h-32 p-4 lg:col-span-1"><div className="flex items-center justify-between"><span className="text-xs text-[#A09F9A]">{copy.dominantSignal}</span><Radio className="h-4 w-4 text-[#B5AA92]"/></div><span className="mt-5 inline-flex rounded-md border border-[#3C3A34] bg-[#1C1B18] px-2.5 py-1 text-xs font-medium text-[#B5AA92]">{signal}</span><small className="mt-2 block text-[11px] text-[#686A6D]">{copy.rulesBased}</small></div>
    </div>
  </section>;
}
