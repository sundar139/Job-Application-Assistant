import type { PipelineStageId, StageState, WorkflowStatus } from "../../types/workflow";
import { Button } from "../common/Button";

const STATUS_LABEL: Record<WorkflowStatus, string> = {
  pending: "Pending",
  running: "Running",
  success: "Done",
  blocked: "Blocked",
  failed: "Failed",
};

const STATUS_TONE: Record<WorkflowStatus, string> = {
  pending: "bg-surface-muted text-slate-300",
  running: "bg-amber-500/20 text-amber-200",
  success: "bg-emerald-500/20 text-emerald-200",
  blocked: "bg-rose-500/20 text-rose-200",
  failed: "bg-rose-600/30 text-rose-100",
};

export type PipelineStageAction = {
  id: PipelineStageId;
  label: string;
  actionLabel: string;
  state: StageState;
  disabled: boolean;
  onRun: () => void;
};

type PipelineProgressProps = {
  stages: PipelineStageAction[];
};

export function PipelineProgress({ stages }: PipelineProgressProps): JSX.Element {
  return (
    <section aria-label="Pipeline progress" className="space-y-2">
      <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-400">Pipeline</h3>
      <ul className="space-y-2">
        {stages.map((stage) => (
          <li
            key={stage.id}
            className="flex items-center justify-between gap-3 rounded-md border border-surface-border bg-surface-base px-3 py-2"
          >
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className="truncate text-sm text-slate-100">{stage.label}</span>
                <span
                  className={`rounded px-1.5 py-0.5 text-[11px] font-medium ${STATUS_TONE[stage.state.status]}`}
                  data-testid={`stage-status-${stage.id}`}
                >
                  {STATUS_LABEL[stage.state.status]}
                </span>
              </div>
              {stage.state.message ? (
                <p className="mt-0.5 text-xs text-slate-400">{stage.state.message}</p>
              ) : null}
            </div>
            <Button
              variant="secondary"
              disabled={stage.disabled || stage.state.status === "running"}
              onClick={stage.onRun}
            >
              {stage.state.status === "running" ? "Working…" : stage.actionLabel}
            </Button>
          </li>
        ))}
      </ul>
    </section>
  );
}
