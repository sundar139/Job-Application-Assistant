import { describe, expect, it } from "vitest";

import { derivePipeline, type PipelineInput } from "../../lib/pipeline";
import type { PipelineStageId, StageState } from "../../types/workflow";

function pendingStages(): Record<PipelineStageId, StageState> {
  return {
    extraction: { status: "pending", message: null },
    fit: { status: "pending", message: null },
    resume: { status: "pending", message: null },
    cover_letter: { status: "pending", message: null },
    render: { status: "pending", message: null },
  };
}

function base(overrides: Partial<PipelineInput> = {}): PipelineInput {
  return {
    hasJobDescription: false,
    hasExtraction: false,
    fitReport: null,
    stages: pendingStages(),
    ...overrides,
  };
}

describe("derivePipeline", () => {
  it("gates extraction on a job description and fit on extraction", () => {
    const empty = derivePipeline(base());
    expect(empty.extraction.canRun).toBe(false);
    expect(empty.extraction.reason).toMatch(/job description/i);
    expect(empty.fit.canRun).toBe(false);

    const withJd = derivePipeline(base({ hasJobDescription: true }));
    expect(withJd.extraction.canRun).toBe(true);
    expect(withJd.fit.canRun).toBe(false);

    const extracted = derivePipeline(base({ hasJobDescription: true, hasExtraction: true }));
    expect(extracted.fit.canRun).toBe(true);
  });

  it("blocks generation and rendering on a low fit score", () => {
    const lowFit = derivePipeline(
      base({
        hasJobDescription: true,
        hasExtraction: true,
        fitReport: { resume_generation_allowed: false, cover_letter_generation_allowed: false },
      }),
    );
    expect(lowFit.resume.canRun).toBe(false);
    expect(lowFit.resume.reason).toMatch(/low fit/i);
    expect(lowFit.cover_letter.canRun).toBe(false);
    expect(lowFit.render.canRun).toBe(false);
  });

  it("enables generation and rendering when fit permits it", () => {
    const allowed = derivePipeline(
      base({
        hasJobDescription: true,
        hasExtraction: true,
        fitReport: { resume_generation_allowed: true, cover_letter_generation_allowed: true },
      }),
    );
    expect(allowed.resume.canRun).toBe(true);
    expect(allowed.cover_letter.canRun).toBe(true);
    expect(allowed.render.canRun).toBe(true);
  });

  it("never allows re-running a stage that is already running", () => {
    const stages = pendingStages();
    stages.extraction = { status: "running", message: null };
    const view = derivePipeline(base({ hasJobDescription: true, stages }));
    expect(view.extraction.canRun).toBe(false);
  });
});
