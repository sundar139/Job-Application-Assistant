import { requestJson } from "./apiClient";
import type { RenderingArtifact } from "../types/artifacts";

export function renderApplication(chatId: string, signal?: AbortSignal): Promise<unknown> {
  return requestJson(`/api/chats/${chatId}/render/application`, { method: "POST", signal });
}

export function listArtifacts(chatId: string): Promise<RenderingArtifact[]> {
  return requestJson<RenderingArtifact[]>(`/api/chats/${chatId}/artifacts`);
}

export function getArtifact(artifactId: string): Promise<RenderingArtifact> {
  return requestJson<RenderingArtifact>(`/api/artifacts/${artifactId}`);
}
