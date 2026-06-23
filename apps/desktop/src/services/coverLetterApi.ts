import { requestJson } from "./apiClient";
import type { CoverLetterContent } from "../types/artifacts";

export function generateCoverLetterForChat(chatId: string, signal?: AbortSignal): Promise<unknown> {
  return requestJson(`/api/chats/${chatId}/cover-letter/generate`, { method: "POST", signal });
}

export function getLatestCoverLetter(chatId: string): Promise<CoverLetterContent> {
  return requestJson<CoverLetterContent>(`/api/chats/${chatId}/cover-letter/latest`);
}
