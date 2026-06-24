import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { EvidenceTracePanel } from "../../components/dashboard/EvidenceTracePanel";
import type { EvidenceTrace } from "../../types/dashboard";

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
  {
    artifact_id: null,
    chat_id: "chat-1",
    artifact_type: "experience_bullet",
    field_path: "experience[0].bullets[0]",
    generated_text: "Unsupported claim with no evidence.",
    sources: [],
    risk_level: "high",
    warning: "No supporting evidence found for this generated text.",
  },
];

describe("EvidenceTracePanel", () => {
  it("renders the source filename and section", () => {
    render(<EvidenceTracePanel traces={TRACES} />);
    expect(screen.getByText("Projects.md")).toBeInTheDocument();
    expect(screen.getByText(/source_descriptions/)).toBeInTheDocument();
  });

  it("renders a missing-evidence warning", () => {
    render(<EvidenceTracePanel traces={TRACES} />);
    expect(
      screen.getByText(/No supporting evidence found for this generated text\./),
    ).toBeInTheDocument();
  });
});
