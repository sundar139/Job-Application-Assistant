import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { FileDropzone } from "../../components/files/FileDropzone";

describe("FileDropzone", () => {
  it("accepts supported files and forwards them with the selected kind", () => {
    const onFiles = vi.fn();
    const onValidationError = vi.fn();
    render(<FileDropzone onFiles={onFiles} onValidationError={onValidationError} />);

    const input = screen.getByLabelText("Upload supporting files");
    const file = new File(["jd"], "jd.md", { type: "text/markdown" });
    fireEvent.change(input, { target: { files: [file] } });

    expect(onFiles).toHaveBeenCalledTimes(1);
    expect(onFiles.mock.calls[0][0][0].name).toBe("jd.md");
    expect(onFiles.mock.calls[0][1]).toBe("job_description");
    expect(onValidationError).not.toHaveBeenCalled();
  });

  it("rejects unsupported file types with a validation message", () => {
    const onFiles = vi.fn();
    const onValidationError = vi.fn();
    render(<FileDropzone onFiles={onFiles} onValidationError={onValidationError} />);

    const input = screen.getByLabelText("Upload supporting files");
    const file = new File(["bin"], "malware.exe", { type: "application/octet-stream" });
    fireEvent.change(input, { target: { files: [file] } });

    expect(onValidationError).toHaveBeenCalledTimes(1);
    expect(onValidationError.mock.calls[0][0]).toMatch(/Unsupported file type/);
    expect(onFiles).not.toHaveBeenCalled();
  });
});
