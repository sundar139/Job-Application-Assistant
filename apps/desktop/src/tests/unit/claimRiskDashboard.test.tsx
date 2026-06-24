import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { ClaimRiskDashboard } from "../../components/dashboard/ClaimRiskDashboard";
import type { ClaimRisk } from "../../types/dashboard";

const RISKS: ClaimRisk[] = [
  {
    claim_text: "Reduced latency by 47% across production services.",
    risk_level: "high",
    reason: "Unsupported metric '47%'",
    recommended_fix: "Remove the unsupported metric.",
    source_field: "projects[0].bullets[0]",
    artifact_type: "resume_bullet",
    chat_id: "chat-1",
  },
  {
    claim_text: "Built Claims Triage Copilot using FastAPI and RAG.",
    risk_level: "low",
    reason: "Claim is directly supported by evidence.",
    recommended_fix: null,
    source_field: "projects[0].bullets[1]",
    artifact_type: "project_bullet",
    chat_id: "chat-1",
  },
];

describe("ClaimRiskDashboard", () => {
  it("renders a high-risk claim and its recommended fix", () => {
    render(<ClaimRiskDashboard claimRisks={RISKS} />);
    expect(
      screen.getByText("Reduced latency by 47% across production services."),
    ).toBeInTheDocument();
    expect(screen.getByText(/Remove the unsupported metric\./)).toBeInTheDocument();
    const highItem = document.querySelector('[data-risk-level="high"]');
    expect(highItem).not.toBeNull();
  });

  it("shows an empty state when there are no claims", () => {
    render(<ClaimRiskDashboard claimRisks={[]} />);
    expect(screen.getByText(/No claim risks recorded yet\./)).toBeInTheDocument();
  });
});
