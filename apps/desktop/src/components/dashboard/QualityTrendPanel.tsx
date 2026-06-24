import type { MetricSummary } from "../../types/metrics";

type QualityTrendPanelProps = {
  summaries: MetricSummary[];
};

export function QualityTrendPanel({ summaries }: QualityTrendPanelProps): JSX.Element {
  return (
    <section className="space-y-2" aria-label="Metric summaries">
      <h3 className="text-sm font-semibold text-slate-100">Logged metric summaries</h3>
      {summaries.length === 0 ? (
        <p className="text-xs text-slate-400">No metrics have been logged yet.</p>
      ) : (
        <table className="w-full text-left text-[11px] text-slate-200">
          <thead className="text-slate-400">
            <tr>
              <th className="py-1">Metric</th>
              <th className="py-1">Stage</th>
              <th className="py-1">Count</th>
              <th className="py-1">Success</th>
              <th className="py-1">Failed</th>
            </tr>
          </thead>
          <tbody>
            {summaries.map((summary) => (
              <tr key={summary.metric_name} className="border-t border-surface-border">
                <td className="py-1">{summary.metric_name}</td>
                <td className="py-1">{summary.stage ?? "—"}</td>
                <td className="py-1">{summary.count}</td>
                <td className="py-1">{summary.success_count}</td>
                <td className="py-1">{summary.failed_count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
