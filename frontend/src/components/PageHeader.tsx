import type { ReactNode } from "react";
import { ChevronRight } from "lucide-react";

interface PageHeaderProps {
  breadcrumb: string;
  title: string;
  subtitle: string;
  actions?: ReactNode;
}

export function PageHeader({ breadcrumb, title, subtitle, actions }: PageHeaderProps) {
  return (
    <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-5 border-b border-[#E2E8F0]">
      <div className="min-w-0 space-y-1">
        <nav
          aria-label="Breadcrumb"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-[#475569] bg-[#F1F5F9] px-2.5 py-0.5 rounded-full"
        >
          <span>Home</span>
          <ChevronRight className="w-3.5 h-3.5 shrink-0 text-[#64748B]" aria-hidden="true" />
          <span className="text-[#0F172A] font-semibold truncate">{breadcrumb}</span>
        </nav>
        <h1 className="font-headline text-2xl sm:text-[26px] leading-tight font-bold tracking-[-0.02em] text-[#0F172A]">
          {title}
        </h1>
        <p className="text-sm text-[#475569]">{subtitle}</p>
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2.5 w-full md:w-auto">{actions}</div>}
    </div>
  );
}
