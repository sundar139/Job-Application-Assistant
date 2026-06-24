import { beforeEach, describe, expect, it } from "vitest";

import { useSettingsStore } from "../../stores/settingsStore";
import { DEFAULT_APP_SETTINGS } from "../../types/settings";

beforeEach(() => {
  useSettingsStore.setState({
    settings: DEFAULT_APP_SETTINGS,
    memories: [],
    notes: [],
    references: [],
    loaded: false,
    saveState: "idle",
    error: null,
  });
});

describe("settingsStore", () => {
  it("exposes backend default model values", () => {
    expect(useSettingsStore.getState().settings.model.jd_parser_model).toBe("qwen3:8b");
    expect(useSettingsStore.getState().settings.model.fit_scorer_model).toBe("deepseek-r1:8b");
  });

  it("updates settings and save state", () => {
    const store = useSettingsStore.getState();
    store.setSettings({
      ...DEFAULT_APP_SETTINGS,
      pdf: { ...DEFAULT_APP_SETTINGS.pdf, enforce_one_page: false },
    });
    store.setSaveState("saved");
    expect(useSettingsStore.getState().settings.pdf.enforce_one_page).toBe(false);
    expect(useSettingsStore.getState().saveState).toBe("saved");
  });
});
