import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("../../hooks/useArtifacts", () => ({
  useArtifacts: () => ({
    resumeContent: { summary: "Original" },
    coverLetterContent: null,
    renderingArtifacts: [],
    validationWarnings: [],
    latestPdfArtifact: null,
    latestArtifact: null,
    loading: false,
    error: null,
    refresh: vi.fn(),
    saveResume: vi.fn(),
    saveCoverLetter: vi.fn(),
  }),
}));

import { ArtifactPanel } from "../../components/layout/ArtifactPanel";
import { useChatStore } from "../../stores/chatStore";

beforeEach(() => {
  useChatStore.setState({ selectedChatId: "chat-1" });
});

describe("ArtifactPanel unsaved-changes guard", () => {
  it("prompts before leaving an edited JSON editor", () => {
    const confirmSpy = vi.spyOn(window, "confirm").mockReturnValue(false);
    render(<ArtifactPanel />);

    fireEvent.click(screen.getByRole("tab", { name: "Résumé" }));
    const editor = screen.getByLabelText("resume_content editor");
    fireEvent.change(editor, { target: { value: '{"summary":"Edited"}' } });

    fireEvent.click(screen.getByRole("tab", { name: "Cover letter" }));

    expect(confirmSpy).toHaveBeenCalledWith(
      expect.stringContaining("unsaved changes"),
    );
    // Cancelled, so the résumé editor is still shown.
    expect(screen.getByLabelText("resume_content editor")).toBeInTheDocument();
    confirmSpy.mockRestore();
  });
});
