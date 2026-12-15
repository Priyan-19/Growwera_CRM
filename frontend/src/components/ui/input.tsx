import type { InputHTMLAttributes } from "react";
import { cn } from "@/utils/cn";

export function Input({ className, ...props }: InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn(
        "w-full h-10 border border-[#E2E8F0] bg-[#FFFFFF] rounded-[6px] px-3.5 py-2 text-base sm:text-[13px] text-[#0F172A] placeholder:text-[#64748B] transition-all duration-150 hover:border-[#CBD5E1] focus:outline-none focus:border-[#0F172A] focus:ring-2 focus:ring-[#0F172A]/10 disabled:bg-[#F1F5F9] disabled:opacity-60",
        className,
      )}
      {...props}
    />
  );
}
