import type { QualityMetricSet } from "../../types/metrics";

type AtsCoverageDashboardProps = {
  quality: QualityMetricSet;
};

export function AtsCoverageDashboard({ quality }: AtsCoverageDashboardProps): JSX.Element {
  const coverage = quality.ats_keyword_coverage;

  return (
    <section className="space-y-2" aria-label="ATS coverage dashboard">
      <h3 className="text-sm font-semibold text-slate-100">ATS keyword coverage</h3>
      {coverage && coverage.available && coverage.value !== null ? (
        <p className="text-lg font-semibold text-slate-100">{coverage.value}%</p>
      ) : (
        <p className="text-sm font-semibold text-amber-300">Not enough data</p>
      )}
      <p className="text-[11px] text-slate-400">
        Average required-keyword coverage across generated résumés. Missing supported
        keywords are listed per résumé in the artifact panel.
      </p>
    </section>
  );
}
