export function ModulePage({ title, description }: { title: string; description: string }) {
  return (
    <div className="space-y-4">
      <div className="border-b border-[#E2E8F0] pb-3">
        <h1 className="text-xl font-bold text-[#0F172A]">{title}</h1>
        <p className="text-xs text-[#475569] mt-0.5">{description}</p>
      </div>
      <div className="bg-[#FFFFFF] border border-[#E2E8F0] rounded-[4px] p-5 text-sm text-[#475569]">
        Module scaffolded and ready for backend API integration.
      </div>
    </div>
  );
}
