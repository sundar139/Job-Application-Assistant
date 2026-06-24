import type { FitReport, PipelineStageId, StageState, WorkflowStatus } from "../types/workflow";

export type PipelineInput = {
  hasJobDescription: boolean;
  hasExtraction: boolean;
  fitReport: Pick<FitReport, "resume_generation_allowed" | "cover_letter_generation_allowed"> | null;
  stages: Record<PipelineStageId, StageState>;
};

export type PipelineStageView = {
  id: PipelineStageId;
  status: WorkflowStatus;
  canRun: boolean;
  reason: string | null;
};

/**
 * Pure derivation of which pipeline stages may run, given the current inputs.
 * Keeping this side-effect free makes the gating deterministic and unit testable.
 */
export function derivePipeline(input: PipelineInput): Record<PipelineStageId, PipelineStageView> {
  const { hasJobDescription, hasExtraction, fitReport, stages } = input;

  const notRunning = (id: PipelineStageId): boolean => stages[id].status !== "running";

  const resumeReason = (): string | null => {
    if (!fitReport) {
      return "Run fit analysis first.";
    }
    return fitReport.resume_generation_allowed ? null : "Blocked by a low fit score.";
  };

  const coverLetterReason = (): string | null => {
    if (!fitReport) {
      return "Run fit analysis first.";
    }
    return fitReport.cover_letter_generation_allowed ? null : "Blocked by a low fit score.";
  };

  return {
    extraction: {
      id: "extraction",
      status: stages.extraction.status,
      canRun: hasJobDescription && notRunning("extraction"),
      reason: hasJobDescription ? null : "Upload a job description first.",
    },
    fit: {
      id: "fit",
      status: stages.fit.status,
      canRun: hasExtraction && notRunning("fit"),
      reason: hasExtraction ? null : "Run extraction first.",
    },
    resume: {
      id: "resume",
      status: stages.resume.status,
      canRun: Boolean(fitReport?.resume_generation_allowed) && notRunning("resume"),
      reason: resumeReason(),
    },
    cover_letter: {
      id: "cover_letter",
      status: stages.cover_letter.status,
      canRun: Boolean(fitReport?.cover_letter_generation_allowed) && notRunning("cover_letter"),
      reason: coverLetterReason(),
    },
    render: {
      id: "render",
      status: stages.render.status,
      canRun: Boolean(fitReport?.resume_generation_allowed) && notRunning("render"),
      reason: fitReport
        ? fitReport.resume_generation_allowed
          ? null
          : "Blocked by a low fit score."
        : "Run fit analysis first.",
    },
  };
}
