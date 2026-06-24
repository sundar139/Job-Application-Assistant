import type { QualityMetricSet } from "../../types/metrics";
import { MetricCard } from "./MetricCard";

type CompileStatsPanelProps = {
  quality: QualityMetricSet;
};

const COMPILE_METRICS = [
  "resume_compile_success_rate",
  "cover_letter_compile_success_rate",
  "one_page_success_rate",
  "latex_compile_error_frequency",
];

export function CompileStatsPanel({ quality }: CompileStatsPanelProps): JSX.Element {
  return (
    <section className="space-y-2" aria-label="Compile statistics">
      <h3 className="text-sm font-semibold text-slate-100">Compile statistics</h3>
      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
        {COMPILE_METRICS.map((name) => {
          const metric = quality[name];
          return metric ? <MetricCard key={name} metric={metric} /> : null;
        })}
      </div>
    </section>
  );
}
