import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { JsonEditor } from "../../components/artifacts/JsonEditor";

describe("JsonEditor", () => {
  it("shows an empty message when there is no content", () => {
    render(<JsonEditor label="resume_content" value={null} emptyMessage="No résumé yet." onSave={vi.fn()} />);
    expect(screen.getByText("No résumé yet.")).toBeInTheDocument();
  });

  it("renders content and saves valid edits", () => {
    const onSave = vi.fn();
    render(
      <JsonEditor
        label="resume_content"
        value={{ summary: "original" }}
        emptyMessage="empty"
        onSave={onSave}
      />,
    );

    const editor = screen.getByLabelText("resume_content editor");
    expect(editor).toHaveValue(JSON.stringify({ summary: "original" }, null, 2));

    // Save is disabled until the document is edited.
    expect(screen.getByRole("button", { name: "Save" })).toBeDisabled();

    fireEvent.change(editor, { target: { value: '{"summary":"edited"}' } });
    expect(screen.getByTestId("json-dirty")).toBeInTheDocument();

    fireEvent.click(screen.getByRole("button", { name: "Save" }));
    expect(onSave).toHaveBeenCalledWith({ summary: "edited" });
  });

  it("blocks saving when the JSON is invalid", () => {
    const onSave = vi.fn();
    render(
      <JsonEditor label="resume_content" value={{ a: 1 }} emptyMessage="empty" onSave={onSave} />,
    );

    const editor = screen.getByLabelText("resume_content editor");
    fireEvent.change(editor, { target: { value: "{not valid json" } });

    expect(screen.getByRole("alert")).toHaveTextContent(/Invalid JSON/);
    expect(screen.getByRole("button", { name: "Save" })).toBeDisabled();
    expect(onSave).not.toHaveBeenCalled();
  });
});
