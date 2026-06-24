import { requestJson } from "./apiClient";
import type {
  EmailContent,
  EmailGenerationResponse,
  StrategyGenerationResponse,
  StrategyPackage,
} from "../types/strategy";

export function generateStrategyForChat(
  chatId: string,
  signal?: AbortSignal,
): Promise<StrategyGenerationResponse> {
  return requestJson<StrategyGenerationResponse>(
    `/api/chats/${chatId}/strategy/generate`,
    { method: "POST", signal },
  );
}

export function getLatestStrategy(
  chatId: string,
  signal?: AbortSignal,
): Promise<StrategyPackage> {
  return requestJson<StrategyPackage>(`/api/chats/${chatId}/strategy/latest`, { signal });
}

export function generateEmailsForChat(
  chatId: string,
  signal?: AbortSignal,
): Promise<EmailGenerationResponse> {
  return requestJson<EmailGenerationResponse>(
    `/api/chats/${chatId}/emails/generate`,
    { method: "POST", signal },
  );
}

export function listEmailsForChat(
  chatId: string,
  signal?: AbortSignal,
): Promise<EmailContent[]> {
  return requestJson<EmailContent[]>(`/api/chats/${chatId}/emails`, { signal });
}
