export function formatLabel(value: string | null | undefined): string {
  if (!value) return "—";
  if (!value.includes("_") && value !== value.toUpperCase()) return value;
  return value
    .split("_")
    .filter(Boolean)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}
