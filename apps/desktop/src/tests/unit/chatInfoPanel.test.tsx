import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ChatInfoPanel } from "../../components/chat/ChatInfoPanel";

vi.mock("../../hooks/useChats", () => ({
  useChats: () => ({
    infoSummary: {
      companyName: "Pond",
      jobTitle: "AI Engineer",
      createdAt: "2026-06-10T09:30:00Z",
      updatedAt: "2026-06-11T12:00:00Z",
      status: "scored",
      fitScore: "72",
      generatedFiles: ["resume.pdf"],
      notes: "Strong match",
      selectedProjects: ["Realtime ranking"],
    },
  }),
}));

describe("ChatInfoPanel", () => {
  it("renders all required metadata fields", () => {
    render(<ChatInfoPanel />);
    for (const label of [
      "Company name",
      "Job title",
      "Date created",
      "Time created",
      "Fit score",
      "Status",
      "Generated files",
      "Notes",
      "Selected projects",
      "Last edited time",
    ]) {
      expect(screen.getByText(label)).toBeInTheDocument();
    }
    expect(screen.getByText("Pond")).toBeInTheDocument();
    expect(screen.getByText("AI Engineer")).toBeInTheDocument();
    expect(screen.getByText("72")).toBeInTheDocument();
    expect(screen.getByText("resume.pdf")).toBeInTheDocument();
    expect(screen.getByText("Realtime ranking")).toBeInTheDocument();
  });
});
