import { requestJson } from "./apiClient";
import type { AppSettings } from "../types/settings";

export function getSettings(): Promise<AppSettings> {
  return requestJson<AppSettings>("/api/settings");
}

export function saveSettings(settings: AppSettings): Promise<AppSettings> {
  return requestJson<AppSettings>("/api/settings", {
    method: "PUT",
    body: settings,
  });
}
