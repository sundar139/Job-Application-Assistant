import type { QualityMetric } from "../../types/metrics";
import { QUALITY_METRIC_LABELS } from "../../types/metrics";

type MetricCardProps = {
  metric: QualityMetric;
};

function formatValue(metric: QualityMetric): string {
  if (metric.value === null) {
    return "—";
  }
  switch (metric.unit) {
    case "percent":
      return `${metric.value}%`;
    case "ms":
      return `${Math.round(metric.value)} ms`;
    case "ratio":
      return metric.value.toFixed(2);
    case "score":
      return metric.value.toFixed(1);
    case "count_per_run":
      return `${metric.value.toFixed(2)} / run`;
    default:
      return String(metric.value);
  }
}

export function MetricCard({ metric }: MetricCardProps): JSX.Element {
  const label = QUALITY_METRIC_LABELS[metric.name] ?? metric.name;

  return (
    <article
      className="space-y-1 rounded-md border border-surface-border bg-surface-base p-3"
      aria-label={`Metric ${label}`}
    >
      <h4 className="text-xs font-medium uppercase tracking-wide text-slate-300">{label}</h4>
      {metric.available ? (
        <p className="text-lg font-semibold text-slate-100">{formatValue(metric)}</p>
      ) : (
        <div>
          <p className="text-sm font-semibold text-amber-300">Not enough data</p>
          {metric.warning ? (
            <p className="text-[11px] text-amber-200/80">{metric.warning}</p>
          ) : null}
        </div>
      )}
      <p className="text-[11px] text-slate-500">Sample size: {metric.sample_size}</p>
    </article>
  );
}
