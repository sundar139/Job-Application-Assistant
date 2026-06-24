import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { UploadedFileList } from "../../components/files/UploadedFileList";
import type { UploadedFile } from "../../types/workflow";

function file(overrides: Partial<UploadedFile>): UploadedFile {
  return {
    localId: "f1",
    documentId: "doc-1",
    filename: "resume.pdf",
    kind: "resume",
    uploadStatus: "uploaded",
    extractionStatus: "pending",
    textPreview: "",
    error: null,
    ...overrides,
  };
}

describe("UploadedFileList", () => {
  it("renders uploaded files with kind and status", () => {
    render(<UploadedFileList files={[file({})]} onRemove={vi.fn()} />);
    expect(screen.getByText("resume.pdf")).toBeInTheDocument();
    expect(screen.getByText("resume")).toBeInTheDocument();
    expect(screen.getByText("Uploaded")).toBeInTheDocument();
  });

  it("invokes onRemove when the remove button is clicked", () => {
    const onRemove = vi.fn();
    render(<UploadedFileList files={[file({})]} onRemove={onRemove} />);
    fireEvent.click(screen.getByRole("button", { name: "Remove resume.pdf" }));
    expect(onRemove).toHaveBeenCalledWith("f1");
  });
});
