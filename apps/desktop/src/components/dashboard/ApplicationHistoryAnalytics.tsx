import type { ApplicationHistory } from "../../types/dashboard";

type ApplicationHistoryAnalyticsProps = {
  history: ApplicationHistory;
};

export function ApplicationHistoryAnalytics({
  history,
}: ApplicationHistoryAnalyticsProps): JSX.Element {
  const statuses = Object.entries(history.status_counts);

  return (
    <section className="space-y-2" aria-label="Application history">
      <h3 className="text-sm font-semibold text-slate-100">Application history</h3>
      <p className="text-xs text-slate-300">
        {history.total_chats} chats · {history.total_applications} applications
      </p>

      {statuses.length > 0 ? (
        <div className="space-y-1">
          <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">
            Status counts
          </h4>
          <ul className="space-y-0.5 text-xs text-slate-200">
            {statuses.map(([status, count]) => (
              <li key={status} className="flex justify-between">
                <span>{status}</span>
                <span className="font-medium">{count}</span>
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      {history.items.length > 0 ? (
        <table className="w-full text-left text-[11px] text-slate-200">
          <thead className="text-slate-400">
            <tr>
              <th className="py-1">Company</th>
              <th className="py-1">Role</th>
              <th className="py-1">Band</th>
              <th className="py-1">Artifacts</th>
            </tr>
          </thead>
          <tbody>
            {history.items.map((item) => (
              <tr key={item.chat_id} className="border-t border-surface-border">
                <td className="py-1">{item.company ?? "—"}</td>
                <td className="py-1">{item.job_title ?? "—"}</td>
                <td className="py-1">{item.score_band?.replace(/_/g, " ") ?? "—"}</td>
                <td className="py-1">{item.generated_artifact_count}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <p className="text-xs text-slate-400">No applications recorded yet.</p>
      )}
    </section>
  );
}
