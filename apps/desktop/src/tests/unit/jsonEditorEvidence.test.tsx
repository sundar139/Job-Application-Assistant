import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { JsonEditor } from "../../components/artifacts/JsonEditor";
import { ValidationWarnings } from "../../components/artifacts/ValidationWarnings";
import type { ClaimRisk, EvidenceTrace } from "../../types/dashboard";

const TRACES: EvidenceTrace[] = [
  {
    artifact_id: null,
    chat_id: "chat-1",
    artifact_type: "project_bullet",
    field_path: "projects[0].bullets[0]",
    generated_text: "Built retrieval augmented generation endpoints.",
    sources: [
      {
        source_filename: "Projects.md",
        source_kind: "projects",
        source_section: "source_descriptions",
        evidence_text: "Built retrieval augmented generation endpoints.",
        character_start: null,
        character_end: null,
      },
    ],
    risk_level: null,
    warning: null,
  },
];

const RISKS: ClaimRisk[] = [
  {
    claim_text: "Reduced latency by 47%.",
    risk_level: "high",
    reason: "Unsupported metric '47%'",
    recommended_fix: "Remove the unsupported metric.",
    evidence_sources: [],
    source_field: "projects[0].bullets[0]",
    artifact_type: "resume_bullet",
    chat_id: "chat-1",
  },
];

describe("JsonEditor evidence traces", () => {
  it("exposes evidence trace access for bullets", () => {
    render(
      <JsonEditor
        label="resume_content"
        value={{ projects: [] }}
        emptyMessage="empty"
        onSave={vi.fn()}
        evidenceTraces={TRACES}
        onRevalidate={vi.fn()}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: /show evidence traces/i }));
    expect(screen.getByText("Projects.md")).toBeInTheDocument();
    expect(screen.getByText(/source_descriptions/)).toBeInTheDocument();
  });

  it("triggers revalidation when the button is clicked", () => {
    const onRevalidate = vi.fn();
    render(
      <JsonEditor
        label="resume_content"
        value={{ projects: [] }}
        emptyMessage="empty"
        onSave={vi.fn()}
        evidenceTraces={TRACES}
        onRevalidate={onRevalidate}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: /revalidate claims & evidence/i }));
    expect(onRevalidate).toHaveBeenCalledTimes(1);
  });
});

describe("ValidationWarnings claim risks", () => {
  it("shows risk level and recommended fix for a high-risk claim", () => {
    render(<ValidationWarnings warnings={[]} claimRisks={RISKS} />);
    expect(screen.getByText("Reduced latency by 47%.")).toBeInTheDocument();
    expect(screen.getByText(/Remove the unsupported metric\./)).toBeInTheDocument();
    const highItem = document.querySelector('[data-risk-level="high"]');
    expect(highItem).not.toBeNull();
  });
});
