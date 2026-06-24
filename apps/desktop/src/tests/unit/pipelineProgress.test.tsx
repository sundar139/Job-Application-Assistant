import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { PipelineProgress, type PipelineStageAction } from "../../components/chat/PipelineProgress";

function stage(overrides: Partial<PipelineStageAction>): PipelineStageAction {
  return {
    id: "resume",
    label: "Résumé generation",
    actionLabel: "Generate résumé",
    state: { status: "pending", message: null },
    disabled: false,
    onRun: vi.fn(),
    ...overrides,
  };
}

describe("PipelineProgress", () => {
  it("renders each stage status and disables blocked actions", () => {
    render(
      <PipelineProgress
        stages={[
          stage({
            id: "resume",
            disabled: true,
            state: { status: "blocked", message: "Fit score is too low." },
          }),
        ]}
      />,
    );

    expect(screen.getByTestId("stage-status-resume")).toHaveTextContent("Blocked");
    expect(screen.getByText("Fit score is too low.")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Generate résumé" })).toBeDisabled();
  });

  it("shows a working label and disables a running stage", () => {
    render(
      <PipelineProgress
        stages={[stage({ id: "extraction", state: { status: "running", message: null } })]}
      />,
    );

    const button = screen.getByRole("button", { name: "Working…" });
    expect(button).toBeDisabled();
    expect(screen.getByTestId("stage-status-extraction")).toHaveTextContent("Running");
  });
});
