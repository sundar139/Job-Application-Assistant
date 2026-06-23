import { requestJson } from "./apiClient";
import type { ResumeContent } from "../types/artifacts";

export function generateResumeForChat(chatId: string, signal?: AbortSignal): Promise<unknown> {
  return requestJson(`/api/chats/${chatId}/resume/generate`, { method: "POST", signal });
}

export function getLatestResume(chatId: string): Promise<ResumeContent> {
  return requestJson<ResumeContent>(`/api/chats/${chatId}/resume/latest`);
}
