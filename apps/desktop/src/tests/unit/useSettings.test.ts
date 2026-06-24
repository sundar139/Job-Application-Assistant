import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const getSettings = vi.fn();
const saveSettings = vi.fn();
const listMemories = vi.fn();
const listNotes = vi.fn();
const listReferences = vi.fn();

vi.mock("../../services/settingsApi", () => ({
  getSettings: () => getSettings(),
  saveSettings: (settings: unknown) => saveSettings(settings),
  listMemories: () => listMemories(),
  listNotes: () => listNotes(),
  listReferences: () => listReferences(),
  createMemory: vi.fn(),
  deleteMemory: vi.fn(),
  createNote: vi.fn(),
  deleteNote: vi.fn(),
  createReference: vi.fn(),
  deleteReference: vi.fn(),
}));

import { useSettings } from "../../hooks/useSettings";
import { useSettingsStore } from "../../stores/settingsStore";
import { DEFAULT_APP_SETTINGS } from "../../types/settings";

beforeEach(() => {
  window.localStorage.clear();
  useSettingsStore.setState({
    settings: DEFAULT_APP_SETTINGS,
    memories: [],
    notes: [],
    references: [],
    loaded: false,
    saveState: "idle",
    error: null,
  });
  getSettings.mockReset();
  saveSettings.mockReset();
  listMemories.mockReset().mockResolvedValue([]);
  listNotes.mockReset().mockResolvedValue([]);
  listReferences.mockReset().mockResolvedValue([]);
});

describe("useSettings", () => {
  it("loads settings from the backend and caches them", async () => {
    const server = {
      ...DEFAULT_APP_SETTINGS,
      saved_memories: { ...DEFAULT_APP_SETTINGS.saved_memories, preferred_resume_style: "concise" },
    };
    getSettings.mockResolvedValue(server);

    const { result } = renderHook(() => useSettings());
    await waitFor(() => expect(result.current.loaded).toBe(true));

    expect(result.current.settings.saved_memories.preferred_resume_style).toBe("concise");
    expect(window.localStorage.getItem("jaa.settings")).toContain("concise");
  });

  it("persists model changes to backend and localStorage", async () => {
    getSettings.mockResolvedValue(DEFAULT_APP_SETTINGS);
    saveSettings.mockImplementation((settings: unknown) => Promise.resolve(settings));

    const { result } = renderHook(() => useSettings());
    await waitFor(() => expect(result.current.loaded).toBe(true));

    await act(async () => {
      await result.current.updateModel({ resume_generator_model: "qwen3:14b" });
    });

    expect(saveSettings).toHaveBeenCalledTimes(1);
    expect(saveSettings.mock.calls[0][0].model.resume_generator_model).toBe("qwen3:14b");
    expect(result.current.saveState).toBe("saved");
    expect(window.localStorage.getItem("jaa.settings")).toContain("qwen3:14b");
  });

  it("falls back to cached settings when the backend is unavailable (restart simulation)", async () => {
    const cached = {
      ...DEFAULT_APP_SETTINGS,
      pdf: { ...DEFAULT_APP_SETTINGS.pdf, enforce_one_page: false },
    };
    window.localStorage.setItem("jaa.settings", JSON.stringify(cached));
    getSettings.mockRejectedValue(new Error("offline"));

    const { result } = renderHook(() => useSettings());
    await waitFor(() => expect(result.current.loaded).toBe(true));

    expect(result.current.settings.pdf.enforce_one_page).toBe(false);
    expect(result.current.error).toBeTruthy();
  });
});
