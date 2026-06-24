import { requestJson } from "./apiClient";
import type { AppSettings, Memory, Note, Reference } from "../types/settings";

export function getSettings(): Promise<AppSettings> {
  return requestJson<AppSettings>("/api/settings");
}

export function saveSettings(settings: AppSettings): Promise<AppSettings> {
  return requestJson<AppSettings>("/api/settings", {
    method: "PUT",
    body: settings,
  });
}

export function listMemories(): Promise<Memory[]> {
  return requestJson<Memory[]>("/api/memories");
}

export function createMemory(payload: { key: string; value: string }): Promise<Memory> {
  return requestJson<Memory>("/api/memories", { method: "POST", body: payload });
}

export function deleteMemory(memoryId: string): Promise<void> {
  return requestJson<void>(`/api/memories/${memoryId}`, { method: "DELETE" });
}

export function listNotes(): Promise<Note[]> {
  return requestJson<Note[]>("/api/notes");
}

export function createNote(payload: { content: string }): Promise<Note> {
  return requestJson<Note>("/api/notes", { method: "POST", body: payload });
}

export function deleteNote(noteId: string): Promise<void> {
  return requestJson<void>(`/api/notes/${noteId}`, { method: "DELETE" });
}

export function listReferences(): Promise<Reference[]> {
  return requestJson<Reference[]>("/api/references");
}

export function createReference(payload: {
  source_type: string;
  source_value: string;
}): Promise<Reference> {
  return requestJson<Reference>("/api/references", { method: "POST", body: payload });
}

export function deleteReference(referenceId: string): Promise<void> {
  return requestJson<void>(`/api/references/${referenceId}`, { method: "DELETE" });
}
