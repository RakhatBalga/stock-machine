import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import type { ButtonHTMLAttributes } from "react";
import { cn } from "../lib/cn";

const buttonVariants = cva("iw-button", { variants:{ variant:{ default:"", outline:"" }, size:{ default:"", compact:"" } }, defaultVariants:{ variant:"default", size:"default" } });
type Props = ButtonHTMLAttributes<HTMLButtonElement> & VariantProps<typeof buttonVariants> & { asChild?:boolean };
export function Button({ className, variant, size, asChild=false, type="button", ...props }:Props) {
  const Component = asChild ? Slot : "button";
  return <Component type={type} className={cn(buttonVariants({variant,size}),className)} {...props} />;
}
