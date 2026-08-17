import { ExternalLink } from "lucide-react";
import type { Transaction } from "../../../entities/company/model/types";
import { TransactionFilter, type TransactionFilterValue } from "../../../features/transaction-filter/ui/transaction-filter";
import { dateDMY, money, number } from "../../../shared/lib/format";
import type { Dictionary } from "../../../shared/config/i18n";
import { CardTitle, Term } from "../../../shared/ui/dashboard";
import { cn } from "../../../shared/lib/cn";

export function InsiderActivity({ transactions, filter, onFilterChange,copy }:{ transactions:Transaction[]; filter:TransactionFilterValue; onFilterChange:(value:TransactionFilterValue)=>void;copy:Dictionary }) {
  const visible=transactions.filter(x=>filter==="ALL"||x.type===filter);
  return <section className="dashboard-container pt-6"><div className="dashboard-card overflow-hidden">
    <CardTitle aside={<TransactionFilter value={filter} onChange={onFilterChange}/>}>{copy.insiderActivity}</CardTitle>
    <div className="muted-scroll overflow-x-auto"><table className="dashboard-table">
      <thead><tr><th>{copy.filedInsider}</th><th>{copy.role}</th><th>{copy.filed}</th><th>{copy.action}</th><th className="numeric">{copy.shares}</th><th className="numeric">{copy.value}</th><th className="numeric"><Term title="How much the transaction changed the insider's reported ownership">{copy.position}</Term></th><th><Term title="Rules-based classification of the transaction context">{copy.signal}</Term></th><th>SEC</th></tr></thead>
      <tbody>{visible.map((item,index)=><tr key={`${item.owner}-${item.date}-${index}`}>
        <td><strong className="block whitespace-nowrap text-[13px] font-medium text-[#F1F1EF]">{item.owner}</strong></td>
        <td><span className="block max-w-52 text-[#A09F9A]">{item.title}</span></td>
        <td className="whitespace-nowrap font-mono text-xs">{dateDMY(item.date)}</td>
        <td><span className={cn("inline-flex rounded-md border px-2 py-1 text-[10px] font-semibold",item.type==="BUY"?"border-[#3D5545] bg-[#19221C] text-[#7FA68A]":"border-[#594140] bg-[#251B1A] text-[#B77B78]")}>{item.type}</span>{item.price&&<small className="ml-2 whitespace-nowrap text-[10px] text-[#686A6D]">@ {money(item.price)}</small>}</td>
        <td className="numeric">{number(item.shares)}</td><td className="numeric !text-[#F1F1EF]">{money(item.value,true)}</td><td className="numeric">{item.positionShare===null?"—":`${item.type==="SELL"?"-":"+"}${item.positionShare.toFixed(1)}%`}</td>
        <td><span className="inline-flex whitespace-nowrap rounded-md border border-[#34373A] bg-[#16181B] px-2 py-1 text-[10px] font-medium text-[#A09F9A]">{item.signal}</span>{item.planned&&<small className="mt-1.5 block text-[10px] text-[#686A6D]">{copy.planned}</small>}</td>
        <td><a className="inline-flex h-8 w-8 items-center justify-center rounded-lg border border-[#34373A] text-[#A09F9A] transition hover:border-[#4A4D50] hover:bg-white/[.03] hover:text-white" href={item.filingUrl} target="_blank" rel="noreferrer" aria-label={`Open SEC filing for ${item.owner}`}><ExternalLink className="h-3.5 w-3.5"/></a></td>
      </tr>)}</tbody>
    </table>{!visible.length&&<div className="px-6 py-16 text-center text-sm text-[#686A6D]">{copy.noTransactions}</div>}</div>
  </div></section>;
}
