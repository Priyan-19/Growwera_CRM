import type { HTMLAttributes } from "react";
import { cn } from "@/utils/cn";

type BadgeTone = "neutral" | "accent" | "success" | "warning" | "destructive";

const TONE_CLASSES: Record<BadgeTone, string> = {
  neutral: "bg-[#F1F5F9] text-[#0F172A] border-[#E2E8F0]",
  accent: "bg-[#FEF3C7] text-[#78350F] border-[#FDE68A]",
  success: "bg-[#DCFCE7] text-[#166534] border-[#BBF7D0]",
  warning: "bg-[#FEF3C7] text-[#92400E] border-[#FDE68A]",
  destructive: "bg-[#FEE2E2] text-[#991B1B] border-[#FECACA]",
};

export function Badge({
  tone = "neutral",
  className,
  ...props
}: HTMLAttributes<HTMLSpanElement> & { tone?: BadgeTone }) {
  return (
    <span
      className={cn(
        "inline-flex items-center px-2.5 py-0.5 text-[11px] font-semibold tracking-wide border rounded-full",
        TONE_CLASSES[tone],
        className,
      )}
      {...props}
    />
  );
}
