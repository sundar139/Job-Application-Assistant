import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ArtifactTabs, type ArtifactTab } from "../../components/artifacts/ArtifactTabs";
import { PdfPreview } from "../../components/artifacts/PdfPreview";
import { ValidationWarnings } from "../../components/artifacts/ValidationWarnings";
import type { RenderingArtifact } from "../../types/artifacts";

const TABS: ArtifactTab[] = [
  { id: "fit", label: "Fit report" },
  { id: "resume", label: "Résumé" },
];

function renderingArtifact(overrides: { compile_success: boolean; pdf_path: string | null }): RenderingArtifact {
  return {
    artifact: {
      artifact_id: "art-1",
      artifact_type: "resume",
      chat_id: "chat-1",
      tex_path: "/data/generated/a.tex",
      pdf_path: overrides.pdf_path,
      log_path: null,
      page_count: 1,
      compile_success: overrides.compile_success,
      validation_status: "valid",
      warnings: [],
      errors: [],
      created_at: null,
    },
    compile_result: {
      success: overrides.compile_success,
      compiler: overrides.compile_success ? "tectonic" : null,
      tex_path: "/data/generated/a.tex",
      pdf_path: overrides.pdf_path,
      log_path: null,
      stdout: "",
      stderr: "",
      errors: [],
      warnings: [],
      duration_ms: 10,
    },
  };
}

describe("ArtifactTabs", () => {
  it("marks the active tab and reports selection", () => {
    const onSelect = vi.fn();
    render(<ArtifactTabs tabs={TABS} active="fit" onSelect={onSelect} />);
    expect(screen.getByRole("tab", { name: "Fit report" })).toHaveAttribute("aria-selected", "true");
    fireEvent.click(screen.getByRole("tab", { name: "Résumé" }));
    expect(onSelect).toHaveBeenCalledWith("resume");
  });
});

describe("ValidationWarnings", () => {
  it("renders the empty state and warning fields", () => {
    const { rerender } = render(<ValidationWarnings warnings={[]} />);
    expect(screen.getByText("No validation warnings.")).toBeInTheDocument();

    rerender(
      <ValidationWarnings
        warnings={[
          {
            check_id: "one_page",
            status: "warning",
            risk_level: "high",
            message: "Résumé exceeds one page",
            recommended_fix: "Trim a bullet",
          },
        ]}
      />,
    );
    expect(screen.getByText("one_page")).toBeInTheDocument();
    expect(screen.getByText("Résumé exceeds one page")).toBeInTheDocument();
    expect(screen.getByText("Fix: Trim a bullet")).toBeInTheDocument();
  });
});

describe("PdfPreview", () => {
  it("shows a no-PDF message when nothing is rendered", () => {
    render(<PdfPreview artifact={null} />);
    expect(screen.getByText(/No rendered PDF yet/)).toBeInTheDocument();
  });

  it("explains a missing compiler cleanly when the PDF is unavailable", () => {
    render(<PdfPreview artifact={renderingArtifact({ compile_success: false, pdf_path: null })} />);
    expect(screen.getByText("PDF preview unavailable.")).toBeInTheDocument();
    expect(screen.getByText(/LaTeX compiler/)).toBeInTheDocument();
  });

  it("renders an embedded object when a PDF is available", () => {
    render(<PdfPreview artifact={renderingArtifact({ compile_success: true, pdf_path: "/data/x.pdf" })} />);
    expect(screen.getByLabelText("resume PDF preview")).toBeInTheDocument();
  });
});
