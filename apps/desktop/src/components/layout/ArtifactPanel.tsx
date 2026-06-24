import { useState } from "react";

import { useArtifactInsights } from "../../hooks/useArtifactInsights";
import { useArtifacts } from "../../hooks/useArtifacts";
import { useChatStore } from "../../stores/chatStore";
import { useWorkflowStore } from "../../stores/workflowStore";
import { ArtifactTabs, type ArtifactTabId } from "../artifacts/ArtifactTabs";
import { JsonEditor } from "../artifacts/JsonEditor";
import { PdfPreview } from "../artifacts/PdfPreview";
import { ValidationWarnings } from "../artifacts/ValidationWarnings";
import { EmptyState } from "../common/EmptyState";
import { EvaluationDashboard } from "../dashboard/EvaluationDashboard";
import { StrategyWorkspace } from "../strategy/StrategyWorkspace";

const TABS = [
  { id: "fit" as const, label: "Fit report" },
  { id: "resume" as const, label: "Résumé" },
  { id: "cover_letter" as const, label: "Cover letter" },
  { id: "rendering" as const, label: "Documents" },
  { id: "validation" as const, label: "Validation" },
  { id: "strategy" as const, label: "Strategy" },
  { id: "dashboard" as const, label: "Dashboard" },
];

export function ArtifactPanel(): JSX.Element {
  const selectedChatId = useChatStore((state) => state.selectedChatId);
  const fitReport = useWorkflowStore((state) => state.fitReport);
  const artifacts = useArtifacts(selectedChatId);
  const insights = useArtifactInsights(selectedChatId);
  const [active, setActive] = useState<ArtifactTabId>("fit");
  const [editorDirty, setEditorDirty] = useState(false);

  const selectTab = (next: ArtifactTabId) => {
    if (
      editorDirty &&
      !window.confirm("You have unsaved changes in the editor. Discard them?")
    ) {
      return;
    }
    setEditorDirty(false);
    setActive(next);
  };

  if (!selectedChatId) {
    return (
      <aside className="border-l border-surface-border bg-surface-panel">
        <EmptyState title="Artifacts" description="Generated artifacts will appear here." />
      </aside>
    );
  }

  return (
    <aside className="flex min-h-0 flex-col border-l border-surface-border bg-surface-panel">
      <header className="border-b border-surface-border px-4 py-3">
        <h2 className="text-sm font-semibold uppercase tracking-wide text-slate-300">Artifacts</h2>
      </header>
      <div className="min-h-0 flex-1 space-y-3 overflow-y-auto p-4">
        <ArtifactTabs tabs={TABS} active={active} onSelect={selectTab} />

        {active === "fit" ? (
          fitReport ? (
            <div className="space-y-2 text-xs text-slate-200">
              <p className="text-sm font-medium">
                Score {Math.round(fitReport.overall_score)} ·{" "}
                {fitReport.score_band.replace(/_/g, " ")}
              </p>
              {fitReport.reality_check ? <p className="text-slate-300">{fitReport.reality_check}</p> : null}
              {fitReport.critical_gaps && fitReport.critical_gaps.length > 0 ? (
                <div>
                  <p className="font-medium text-slate-100">Critical gaps</p>
                  <ul className="list-inside list-disc">
                    {fitReport.critical_gaps.map((gap) => (
                      <li key={gap}>{gap}</li>
                    ))}
                  </ul>
                </div>
              ) : null}
              {fitReport.action_plan && fitReport.action_plan.length > 0 ? (
                <div>
                  <p className="font-medium text-slate-100">Action plan</p>
                  <ul className="list-inside list-disc">
                    {fitReport.action_plan.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                </div>
              ) : null}
            </div>
          ) : (
            <p className="text-xs text-slate-400">Run fit analysis to see the fit report here.</p>
          )
        ) : null}

        {active === "resume" ? (
          <JsonEditor
            label="resume_content"
            value={artifacts.resumeContent}
            emptyMessage="No résumé generated yet."
            onSave={artifacts.saveResume}
            onDirtyChange={setEditorDirty}
            evidenceTraces={insights.resumeTraces}
            onRevalidate={() => void insights.revalidate()}
            revalidating={insights.loading}
          />
        ) : null}

        {active === "cover_letter" ? (
          <JsonEditor
            label="cover_letter_content"
            value={artifacts.coverLetterContent}
            emptyMessage="No cover letter generated yet."
            onSave={artifacts.saveCoverLetter}
            onDirtyChange={setEditorDirty}
            evidenceTraces={insights.coverLetterTraces}
            onRevalidate={() => void insights.revalidate()}
            revalidating={insights.loading}
          />
        ) : null}

        {active === "rendering" ? <PdfPreview artifact={artifacts.latestArtifact} /> : null}

        {active === "validation" ? (
          <ValidationWarnings
            warnings={artifacts.validationWarnings}
            claimRisks={insights.claimRisks}
          />
        ) : null}

        {active === "strategy" ? <StrategyWorkspace chatId={selectedChatId} /> : null}

        {active === "dashboard" ? <EvaluationDashboard /> : null}
      </div>
    </aside>
  );
}
