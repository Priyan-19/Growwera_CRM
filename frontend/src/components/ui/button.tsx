import type { ButtonHTMLAttributes } from "react";
import { cn } from "@/utils/cn";

type ButtonVariant = "primary" | "accent" | "secondary" | "outline" | "destructive" | "ghost";
type ButtonSize = "sm" | "md" | "lg";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: ButtonSize;
}

const VARIANT_CLASSES: Record<ButtonVariant, string> = {
  primary: "bg-[#0F172A] hover:bg-[#1E293B] text-[#FFFFFF] border border-[#0F172A] shadow-xs",
  accent: "bg-[#F7B500] hover:bg-[#E5A700] text-[#0F172A] border border-[#F7B500] shadow-xs",
  secondary: "bg-[#334155] hover:bg-[#475569] text-[#FFFFFF] border border-[#334155] shadow-xs",
  outline: "bg-[#FFFFFF] hover:bg-[#F1F5F9] hover:border-[#CBD5E1] text-[#0F172A] border border-[#E2E8F0]",
  destructive: "bg-[#B91C1C] hover:bg-[#991B1B] text-[#FFFFFF] border border-[#B91C1C] shadow-xs",
  ghost: "bg-transparent hover:bg-[#F1F5F9] text-[#475569] hover:text-[#0F172A] border border-transparent",
};

const SIZE_CLASSES: Record<ButtonSize, string> = {
  sm: "h-8 px-3 text-xs",
  md: "h-9 px-4 text-[13px]",
  lg: "h-10 px-5 text-sm",
};

export function Button({
  variant = "primary",
  size = "md",
  className,
  type = "button",
  ...props
}: ButtonProps) {
  return (
    <button
      type={type}
      className={cn(
        "inline-flex items-center justify-center gap-1.5 font-semibold rounded-[6px] cursor-pointer transition-all duration-150 active:scale-[0.98] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0F172A] focus-visible:ring-offset-1 disabled:opacity-60 disabled:cursor-not-allowed disabled:active:scale-100",
        VARIANT_CLASSES[variant],
        SIZE_CLASSES[size],
        className,
      )}
      {...props}
    />
  );
}
