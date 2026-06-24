import type { ApplicationHistory } from "../../types/dashboard";

type FitScoreAnalyticsProps = {
  history: ApplicationHistory;
};

export function FitScoreAnalytics({ history }: FitScoreAnalyticsProps): JSX.Element {
  const scores = history.items
    .map((item) => item.overall_score)
    .filter((score): score is number => score !== null);
  const average =
    scores.length > 0 ? scores.reduce((sum, value) => sum + value, 0) / scores.length : null;

  return (
    <section className="space-y-2" aria-label="Fit score analytics">
      <h3 className="text-sm font-semibold text-slate-100">Fit score analytics</h3>
      <p className="text-xs text-slate-300">
        {average === null
          ? "No scored applications yet."
          : `Average score ${average.toFixed(1)} across ${scores.length} applications.`}
      </p>
      <div className="space-y-1">
        <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">
          Score band distribution
        </h4>
        {history.score_band_counts.length === 0 ? (
          <p className="text-xs text-slate-400">No score bands recorded.</p>
        ) : (
          <ul className="space-y-0.5 text-xs text-slate-200">
            {history.score_band_counts.map((band) => (
              <li key={band.score_band} className="flex justify-between">
                <span>{band.score_band.replace(/_/g, " ")}</span>
                <span className="font-medium">{band.count}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </section>
  );
}
