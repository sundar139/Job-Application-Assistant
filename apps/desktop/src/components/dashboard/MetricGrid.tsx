import type { QualityMetricSet } from "../../types/metrics";
import { QUALITY_METRIC_NAMES } from "../../types/metrics";
import { MetricCard } from "./MetricCard";

type MetricGridProps = {
  quality: QualityMetricSet;
};

export function MetricGrid({ quality }: MetricGridProps): JSX.Element {
  return (
    <section className="space-y-2" aria-label="Quality metrics">
      <h3 className="text-sm font-semibold text-slate-100">Quality metrics</h3>
      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
        {QUALITY_METRIC_NAMES.map((name) => {
          const metric = quality[name];
          if (!metric) {
            return null;
          }
          return <MetricCard key={name} metric={metric} />;
        })}
      </div>
    </section>
  );
}
