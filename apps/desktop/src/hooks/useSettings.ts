import { useCallback, useEffect } from "react";

import { describeApiError } from "../services/apiClient";
import {
  createMemory,
  createNote,
  createReference,
  deleteMemory,
  deleteNote,
  deleteReference,
  getSettings,
  listMemories,
  listNotes,
  listReferences,
  saveSettings,
} from "../services/settingsApi";
import { useSettingsStore } from "../stores/settingsStore";
import {
  DEFAULT_APP_SETTINGS,
  type AppSettings,
  type ModelSettings,
  type PdfSettings,
  type SavedMemories,
} from "../types/settings";

const STORAGE_KEY = "jaa.settings";

function readCachedSettings(): AppSettings | null {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    return raw ? (JSON.parse(raw) as AppSettings) : null;
  } catch {
    return null;
  }
}

function writeCachedSettings(settings: AppSettings): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(settings));
  } catch {
    // localStorage may be unavailable; backend remains the source of truth.
  }
}

export function useSettings() {
  const {
    settings,
    memories,
    notes,
    references,
    loaded,
    saveState,
    error,
    setSettings,
    setMemories,
    setNotes,
    setReferences,
    setLoaded,
    setSaveState,
    setError,
  } = useSettingsStore();

  useEffect(() => {
    if (loaded) {
      return;
    }
    const cached = readCachedSettings();
    if (cached) {
      setSettings(cached);
    }
    void (async () => {
      try {
        const [serverSettings, serverMemories, serverNotes, serverReferences] = await Promise.all([
          getSettings(),
          listMemories(),
          listNotes(),
          listReferences(),
        ]);
        setSettings(serverSettings);
        writeCachedSettings(serverSettings);
        setMemories(serverMemories);
        setNotes(serverNotes);
        setReferences(serverReferences);
      } catch (err) {
        // Backend unavailable: keep cached settings (or defaults) so the UI still works.
        if (!cached) {
          setSettings(DEFAULT_APP_SETTINGS);
        }
        setError(describeApiError(err));
      } finally {
        setLoaded(true);
      }
    })();
  }, [loaded, setError, setLoaded, setMemories, setNotes, setReferences, setSettings]);

  const persist = useCallback(
    async (next: AppSettings) => {
      setSettings(next);
      writeCachedSettings(next);
      setSaveState("saving");
      setError(null);
      try {
        const saved = await saveSettings(next);
        setSettings(saved);
        writeCachedSettings(saved);
        setSaveState("saved");
      } catch (err) {
        setSaveState("error");
        setError(describeApiError(err));
      }
    },
    [setError, setSaveState, setSettings],
  );

  const updateSavedMemories = useCallback(
    (changes: Partial<SavedMemories>) =>
      persist({ ...settings, saved_memories: { ...settings.saved_memories, ...changes } }),
    [persist, settings],
  );

  const updateModel = useCallback(
    (changes: Partial<ModelSettings>) =>
      persist({ ...settings, model: { ...settings.model, ...changes } }),
    [persist, settings],
  );

  const updatePdf = useCallback(
    (changes: Partial<PdfSettings>) =>
      persist({ ...settings, pdf: { ...settings.pdf, ...changes } }),
    [persist, settings],
  );

  const addNote = useCallback(
    async (content: string) => {
      if (!content.trim()) {
        return;
      }
      try {
        const created = await createNote({ content: content.trim() });
        setNotes([created, ...notes]);
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [notes, setError, setNotes],
  );

  const removeNote = useCallback(
    async (noteId: string) => {
      try {
        await deleteNote(noteId);
        setNotes(notes.filter((note) => note.id !== noteId));
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [notes, setError, setNotes],
  );

  const addReference = useCallback(
    async (sourceType: string, sourceValue: string) => {
      if (!sourceType.trim() || !sourceValue.trim()) {
        return;
      }
      try {
        const created = await createReference({
          source_type: sourceType.trim(),
          source_value: sourceValue.trim(),
        });
        setReferences([created, ...references]);
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [references, setError, setReferences],
  );

  const removeReference = useCallback(
    async (referenceId: string) => {
      try {
        await deleteReference(referenceId);
        setReferences(references.filter((reference) => reference.id !== referenceId));
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [references, setError, setReferences],
  );

  const addMemory = useCallback(
    async (key: string, value: string) => {
      if (!key.trim()) {
        return;
      }
      try {
        const created = await createMemory({ key: key.trim(), value: value.trim() });
        setMemories([...memories, created]);
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [memories, setError, setMemories],
  );

  const removeMemory = useCallback(
    async (memoryId: string) => {
      try {
        await deleteMemory(memoryId);
        setMemories(memories.filter((memory) => memory.id !== memoryId));
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [memories, setError, setMemories],
  );

  return {
    settings,
    memories,
    notes,
    references,
    loaded,
    saveState,
    error,
    updateSavedMemories,
    updateModel,
    updatePdf,
    addNote,
    removeNote,
    addReference,
    removeReference,
    addMemory,
    removeMemory,
  };
}
