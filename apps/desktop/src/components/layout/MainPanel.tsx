import { useMemo } from "react";

import { useWorkflow } from "../../hooks/useWorkflow";
import { useChatStore } from "../../stores/chatStore";
import type { StageState } from "../../types/workflow";
import type { PipelineStageAction } from "../chat/PipelineProgress";
import { MessageComposer } from "../chat/MessageComposer";
import { MessageThread } from "../chat/MessageThread";
import { PipelineProgress } from "../chat/PipelineProgress";
import { EmptyState } from "../common/EmptyState";
import { ErrorBanner } from "../common/ErrorBanner";
import { FileDropzone } from "../files/FileDropzone";
import { UploadedFileList } from "../files/UploadedFileList";

export function MainPanel(): JSX.Element {
  const chats = useChatStore((state) => state.chats);
  const selectedChatId = useChatStore((state) => state.selectedChatId);

  const selectedChat = chats.find((chat) => chat.id === selectedChatId) ?? null;

  const workflow = useWorkflow(selectedChatId);

  const stageActions: PipelineStageAction[] = useMemo(() => {
    const { pipeline, stages } = workflow;
    const withReason = (id: keyof typeof stages): StageState => {
      const view = pipeline[id];
      // Surface a blocked/prerequisite reason on otherwise-idle stages.
      if (stages[id].message === null && !view.canRun && view.reason && stages[id].status === "pending") {
        return { status: stages[id].status, message: view.reason };
      }
      return stages[id];
    };

    return [
      {
        id: "extraction",
        label: "Structured extraction",
        actionLabel: "Run extraction",
        state: withReason("extraction"),
        disabled: !pipeline.extraction.canRun,
        onRun: () => {
          void workflow.runExtractionStage();
        },
      },
      {
        id: "fit",
        label: "Fit analysis",
        actionLabel: "Run fit analysis",
        state: withReason("fit"),
        disabled: !pipeline.fit.canRun,
        onRun: () => {
          void workflow.runFitStage();
        },
      },
      {
        id: "resume",
        label: "Résumé generation",
        actionLabel: "Generate résumé",
        state: withReason("resume"),
        disabled: !pipeline.resume.canRun,
        onRun: () => {
          void workflow.generateResumeStage();
        },
      },
      {
        id: "cover_letter",
        label: "Cover letter generation",
        actionLabel: "Generate cover letter",
        state: withReason("cover_letter"),
        disabled: !pipeline.cover_letter.canRun,
        onRun: () => {
          void workflow.generateCoverLetterStage();
        },
      },
      {
        id: "render",
        label: "Render application documents",
        actionLabel: "Render documents",
        state: withReason("render"),
        disabled: !pipeline.render.canRun,
        onRun: () => {
          void workflow.renderStage();
        },
      },
    ];
  }, [workflow]);

  if (!selectedChatId) {
    return (
      <main className="flex items-center justify-center border-x border-surface-border bg-surface-base p-6">
        <EmptyState
          title="No application selected"
          description="Create a new chat from the sidebar to start working on a job application."
        />
      </main>
    );
  }

  const fit = workflow.fitReport;

  return (
    <main className="flex min-h-0 flex-col border-x border-surface-border bg-surface-base">
      <header className="border-b border-surface-border px-4 py-3">
        <h2 className="text-sm font-semibold tracking-tight">
          {selectedChat?.company_name && selectedChat?.job_title
            ? `${selectedChat.company_name} – ${selectedChat.job_title}`
            : "Untitled Application"}
        </h2>
      </header>

      <div className="min-h-0 flex-1 space-y-4 overflow-y-auto p-4">
        {workflow.error ? (
          <ErrorBanner message={workflow.error} onDismiss={() => workflow.setError(null)} />
        ) : null}

        <section aria-label="Supporting files" className="space-y-3">
          <FileDropzone
            disabled={workflow.uploading}
            onFiles={(files, kind) => {
              void workflow.uploadFiles(files, kind);
            }}
            onValidationError={(message) => workflow.setError(message)}
          />
          <UploadedFileList files={workflow.files} onRemove={workflow.removeFile} />
        </section>

        {fit ? (
          <section
            aria-label="Fit summary"
            className={`rounded-md border px-3 py-2 text-sm ${
              workflow.lowFit
                ? "border-rose-700/60 bg-rose-950/30 text-rose-100"
                : "border-emerald-700/50 bg-emerald-950/20 text-emerald-100"
            }`}
          >
            <p className="font-medium">
              Fit score: {Math.round(fit.overall_score)} ({fit.score_band.replace(/_/g, " ")})
            </p>
            {workflow.lowFit ? (
              <p className="mt-1 text-xs">
                Fit is below threshold. Résumé, cover letter, and rendering are blocked. Review the
                gaps and action plan in the artifact panel.
              </p>
            ) : null}
            {fit.critical_gaps && fit.critical_gaps.length > 0 ? (
              <ul className="mt-1 list-inside list-disc text-xs">
                {fit.critical_gaps.slice(0, 3).map((gap) => (
                  <li key={gap}>{gap}</li>
                ))}
              </ul>
            ) : null}
          </section>
        ) : null}

        <PipelineProgress stages={stageActions} />

        <section aria-label="Messages" className="space-y-2">
          <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-400">Conversation</h3>
          <MessageThread messages={workflow.messages} />
        </section>
      </div>

      <div className="px-4 pb-4">
        <MessageComposer
          onSend={workflow.sendMessage}
          onUseAsJobDescription={(content) => workflow.saveTextAsJobDescription(content)}
        />
      </div>
    </main>
  );
}
