export const money = (value:number|null, compact=false) => value === null ? "—" : new Intl.NumberFormat("en-US", { style:"currency", currency:"USD", maximumFractionDigits:compact?1:0, notation:compact?"compact":"standard" }).format(value);
export const number = (value:number) => new Intl.NumberFormat("en-US", { maximumFractionDigits:0 }).format(value);
export const dateDMY = (value:string) => {
  const parsed=new Date(value); if(Number.isNaN(parsed.getTime())) return "—";
  return `${String(parsed.getUTCDate()).padStart(2,"0")}.${String(parsed.getUTCMonth()+1).padStart(2,"0")}.${parsed.getUTCFullYear()}`;
};
export const inCurrency = (usd:number, currency:string, rate:number) => new Intl.NumberFormat(currency==="KZT"?"kk-KZ":"en-US", { style:"currency", currency, maximumFractionDigits:currency==="JPY"||currency==="KZT"?0:2 }).format(usd*rate);
