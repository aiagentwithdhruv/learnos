import { cn } from "@/lib/utils";

interface ProgressProps {
  value: number;
  className?: string;
  size?: "sm" | "md" | "lg";
}

export function Progress({ value, className, size = "md" }: ProgressProps) {
  const heights = { sm: "h-1.5", md: "h-2.5", lg: "h-4" };
  const clamped = Math.min(100, Math.max(0, value));

  return (
    <div className={cn("w-full bg-gray-100 rounded-full overflow-hidden", heights[size], className)}>
      <div
        className={cn(
          "h-full rounded-full transition-all duration-500 ease-out",
          clamped >= 100 ? "bg-success" : "bg-brand"
        )}
        style={{ width: `${clamped}%` }}
      />
    </div>
  );
}
