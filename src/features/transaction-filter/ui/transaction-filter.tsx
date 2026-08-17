import { Button } from "../../../shared/ui/button";
import { cn } from "../../../shared/lib/cn";
import { activeSegmentClass, segmentClass, segmentedClass } from "../../../shared/ui/dashboard";
export type TransactionFilterValue = "ALL"|"BUY"|"SELL";
export function TransactionFilter({ value, onChange }:{ value:TransactionFilterValue; onChange:(value:TransactionFilterValue)=>void }) {
  return <div className={segmentedClass} role="group" aria-label="Filter transactions">{(["ALL","BUY","SELL"] as const).map((item)=><Button key={item} className={cn(segmentClass,value===item&&activeSegmentClass)} onClick={()=>onChange(item)}>{item}</Button>)}</div>;
}
