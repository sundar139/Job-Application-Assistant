import { render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ChatInfoPanel } from "../../components/chat/ChatInfoPanel";
import { useArtifactStore } from "../../stores/artifactStore";
import { useWorkflowStore } from "../../stores/workflowStore";
import type { RenderingArtifact } from "../../types/artifacts";
import type { FitReport } from "../../types/workflow";

vi.mock("../../hooks/useChats", () => ({
  useChats: () => ({
    infoSummary: {
      companyName: "Pond",
      jobTitle: "AI Engineer",
      createdAt: "2026-06-10T09:30:00Z",
      updatedAt: "2026-06-11T12:00:00Z",
      status: "scored",
      fitScore: "-",
      generatedFiles: [],
      notes: "Strong match",
      selectedProjects: [],
    },
  }),
}));

function resumeArtifact(): RenderingArtifact {
  return {
    artifact: {
      artifact_id: "art-1",
      artifact_type: "resume",
      chat_id: "chat-1",
      tex_path: "/data/a.tex",
      pdf_path: "/data/a.pdf",
      log_path: null,
      page_count: 1,
      compile_success: true,
      validation_status: "valid",
      warnings: [],
      errors: [],
      created_at: null,
    },
    compile_result: {
      success: true,
      compiler: "tectonic",
      tex_path: "/data/a.tex",
      pdf_path: "/data/a.pdf",
      log_path: null,
      stdout: "",
      stderr: "",
      errors: [],
      warnings: [],
      duration_ms: 5,
    },
  };
}

const fitReport = {
  overall_score: 72,
  score_band: "good_fit",
  recommendation: "apply",
  resume_generation_allowed: true,
  cover_letter_generation_allowed: true,
  top_project_candidates: [{ project_name: "Realtime ranking" }],
} as unknown as FitReport;

beforeEach(() => {
  useArtifactStore.setState({ renderingArtifacts: [resumeArtifact()] });
  useWorkflowStore.setState({ fitReport });
});

describe("ChatInfoPanel", () => {
  it("renders all required metadata fields with generated files and projects", () => {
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
    expect(screen.getByText("Résumé (PDF)")).toBeInTheDocument();
    expect(screen.getByText("Realtime ranking")).toBeInTheDocument();
  });
});
