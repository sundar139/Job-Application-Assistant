import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { DEFAULT_APP_SETTINGS } from "../../types/settings";

vi.mock("../../hooks/useSettings", () => ({
  useSettings: () => ({
    settings: DEFAULT_APP_SETTINGS,
    memories: [],
    notes: [],
    references: [],
    loaded: true,
    saveState: "idle",
    error: null,
    updateSavedMemories: vi.fn(),
    updateModel: vi.fn(),
    updatePdf: vi.fn(),
    addNote: vi.fn(),
    removeNote: vi.fn(),
    addReference: vi.fn(),
    removeReference: vi.fn(),
    addMemory: vi.fn(),
    removeMemory: vi.fn(),
  }),
}));

import { SettingsPanel } from "../../components/layout/SettingsPanel";

describe("SettingsPanel", () => {
  it("renders all settings sections", () => {
    render(<SettingsPanel />);
    expect(screen.getByRole("region", { name: "Saved memories" })).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "Notes" })).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "References" })).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "Model settings" })).toBeInTheDocument();
    expect(screen.getByRole("region", { name: "PDF settings" })).toBeInTheDocument();
  });

  it("shows backend default model values", () => {
    render(<SettingsPanel />);
    expect(screen.getAllByDisplayValue("qwen3:8b").length).toBeGreaterThanOrEqual(3);
    expect(screen.getByDisplayValue("deepseek-r1:8b")).toBeInTheDocument();
    expect(screen.getByDisplayValue("nomic-embed-text")).toBeInTheDocument();
  });
});
