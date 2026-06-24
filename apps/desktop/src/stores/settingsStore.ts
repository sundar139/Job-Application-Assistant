import { create } from "zustand";

import { DEFAULT_APP_SETTINGS, type AppSettings, type Memory, type Note, type Reference } from "../types/settings";

export type SaveState = "idle" | "saving" | "saved" | "error";

type SettingsStoreState = {
  settings: AppSettings;
  memories: Memory[];
  notes: Note[];
  references: Reference[];
  loaded: boolean;
  saveState: SaveState;
  error: string | null;
  setSettings: (settings: AppSettings) => void;
  setMemories: (memories: Memory[]) => void;
  setNotes: (notes: Note[]) => void;
  setReferences: (references: Reference[]) => void;
  setLoaded: (loaded: boolean) => void;
  setSaveState: (saveState: SaveState) => void;
  setError: (error: string | null) => void;
};

export const useSettingsStore = create<SettingsStoreState>((set) => ({
  settings: DEFAULT_APP_SETTINGS,
  memories: [],
  notes: [],
  references: [],
  loaded: false,
  saveState: "idle",
  error: null,
  setSettings: (settings) => set(() => ({ settings })),
  setMemories: (memories) => set(() => ({ memories })),
  setNotes: (notes) => set(() => ({ notes })),
  setReferences: (references) => set(() => ({ references })),
  setLoaded: (loaded) => set(() => ({ loaded })),
  setSaveState: (saveState) => set(() => ({ saveState })),
  setError: (error) => set(() => ({ error })),
}));
