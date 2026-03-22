import { Card } from "@/components/ui/Card";
import { cn } from "@/lib/utils";

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: React.ReactNode;
  trend?: { value: number; positive: boolean };
  className?: string;
}

export function MetricCard({ title, value, subtitle, icon, trend, className }: MetricCardProps) {
  return (
    <Card className={cn("flex items-start justify-between", className)}>
      <div>
        <p className="text-sm text-text-muted mb-1">{title}</p>
        <p className="text-2xl font-bold text-text-primary">{value}</p>
        {subtitle && <p className="text-xs text-text-muted mt-1">{subtitle}</p>}
        {trend && (
          <p className={cn("text-xs mt-1 font-medium", trend.positive ? "text-success" : "text-error")}>
            {trend.positive ? "+" : ""}{trend.value}%
          </p>
        )}
      </div>
      {icon && <div className="text-brand/60">{icon}</div>}
    </Card>
  );
}
