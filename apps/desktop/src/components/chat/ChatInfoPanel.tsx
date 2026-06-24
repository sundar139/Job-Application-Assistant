import { useMemo } from "react";

import { useChats } from "../../hooks/useChats";
import { useArtifactStore } from "../../stores/artifactStore";
import { useWorkflowStore } from "../../stores/workflowStore";

function formatDateTime(value: string): string {
  const date = new Date(value);
  return `${date.toLocaleDateString()} ${date.toLocaleTimeString()}`;
}

export function ChatInfoPanel(): JSX.Element {
  const { infoSummary } = useChats();
  const renderingArtifacts = useArtifactStore((state) => state.renderingArtifacts);
  const fitReport = useWorkflowStore((state) => state.fitReport);

  const generatedFiles = useMemo(
    () =>
      renderingArtifacts.map((result) => {
        const kind = result.artifact.artifact_type === "resume" ? "Résumé" : "Cover letter";
        return `${kind} (${result.artifact.compile_success ? "PDF" : "LaTeX"})`;
      }),
    [renderingArtifacts],
  );

  const selectedProjects = useMemo(
    () => (fitReport?.top_project_candidates ?? []).map((project) => project.project_name),
    [fitReport],
  );

  const fitScore = fitReport ? String(Math.round(fitReport.overall_score)) : infoSummary.fitScore;

  const metadata = useMemo(
    () => [
      ["Company name", infoSummary.companyName],
      ["Job title", infoSummary.jobTitle],
      ["Date created", formatDateTime(infoSummary.createdAt)],
      ["Time created", formatDateTime(infoSummary.createdAt)],
      ["Fit score", fitScore],
      ["Status", infoSummary.status],
      ["Generated files", generatedFiles.join(", ") || "-"],
      ["Notes", infoSummary.notes || "-"],
      ["Selected projects", selectedProjects.join(", ") || "-"],
      ["Last edited time", formatDateTime(infoSummary.updatedAt)],
    ],
    [fitScore, generatedFiles, infoSummary, selectedProjects],
  );

  return (
    <dl className="space-y-3 text-sm">
      {metadata.map(([label, value]) => (
        <div key={label}>
          <dt className="text-xs uppercase tracking-wide text-slate-400">{label}</dt>
          <dd className="mt-1 text-slate-100">{value}</dd>
        </div>
      ))}
    </dl>
  );
}
