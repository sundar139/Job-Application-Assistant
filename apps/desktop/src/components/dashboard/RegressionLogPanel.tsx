import type { RegressionLogSummary } from "../../types/dashboard";

type RegressionLogPanelProps = {
  summary: RegressionLogSummary;
};

export function RegressionLogPanel({ summary }: RegressionLogPanelProps): JSX.Element {
  return (
    <section className="space-y-2" aria-label="Regression log">
      <h3 className="text-sm font-semibold text-slate-100">Regression log</h3>
      <p className="text-[11px] text-slate-400">
        {summary.complete_entries} complete of {summary.total_entries} documented entries
      </p>
      {summary.entries.length === 0 ? (
        <p className="text-xs text-slate-400">No regression log entries found.</p>
      ) : (
        <ul className="space-y-2">
          {summary.entries.map((entry, index) => (
            <li
              key={index}
              className="space-y-1 rounded-md border border-surface-border bg-surface-base p-2 text-xs text-slate-200"
            >
              <p className="font-medium text-slate-100">{entry.title ?? "Regression entry"}</p>
              {entry.mistake ? <p><span className="text-slate-400">Mistake:</span> {entry.mistake}</p> : null}
              {entry.root_cause ? (
                <p><span className="text-slate-400">Root cause:</span> {entry.root_cause}</p>
              ) : null}
              {entry.fix ? <p><span className="text-slate-400">Fix:</span> {entry.fix}</p> : null}
              {entry.regression ? (
                <p><span className="text-slate-400">Regression:</span> {entry.regression}</p>
              ) : null}
              {entry.lesson ? <p><span className="text-slate-400">Lesson:</span> {entry.lesson}</p> : null}
              {entry.prevention ? (
                <p><span className="text-slate-400">Prevention:</span> {entry.prevention}</p>
              ) : null}
              {!entry.is_complete ? (
                <p className="text-amber-300">Incomplete entry — missing fields.</p>
              ) : null}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
