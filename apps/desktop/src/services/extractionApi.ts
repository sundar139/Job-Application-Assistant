import { requestJson } from "./apiClient";
import type { StructuredExtraction } from "../types/workflow";

type ExtractionRunInput = {
  job_description_document_id?: string;
  resume_document_id?: string;
  projects_document_id?: string;
  experience_document_id?: string;
};

export function runExtraction(chatId: string, input: ExtractionRunInput, signal?: AbortSignal): Promise<StructuredExtraction> {
  return requestJson<StructuredExtraction>(`/api/chats/${chatId}/extraction/run`, {
    method: "POST",
    body: input,
    signal,
  });
}
