import { useMemo } from "react";

import { useChats } from "../../hooks/useChats";

function formatDateTime(value: string): string {
  const date = new Date(value);
  return `${date.toLocaleDateString()} ${date.toLocaleTimeString()}`;
}

export function ChatInfoPanel(): JSX.Element {
  const { infoSummary } = useChats();

  const metadata = useMemo(
    () => [
      ["Company name", infoSummary.companyName],
      ["Job title", infoSummary.jobTitle],
      ["Date created", formatDateTime(infoSummary.createdAt)],
      ["Time created", formatDateTime(infoSummary.createdAt)],
      ["Fit score", infoSummary.fitScore],
      ["Status", infoSummary.status],
      ["Generated files", infoSummary.generatedFiles.join(", ") || "-"],
      ["Notes", infoSummary.notes || "-"],
      ["Selected projects", infoSummary.selectedProjects.join(", ") || "-"],
      ["Last edited time", formatDateTime(infoSummary.updatedAt)],
    ],
    [infoSummary],
  );

  return (
    <aside className="h-full border-l border-surface-border bg-surface-panel p-4">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300">Chat Info</h2>
      <dl className="mt-3 space-y-3 text-sm">
        {metadata.map(([label, value]) => (
          <div key={label}>
            <dt className="text-xs uppercase tracking-wide text-slate-400">{label}</dt>
            <dd className="mt-1 text-slate-100">{value}</dd>
          </div>
        ))}
      </dl>
    </aside>
  );
}
