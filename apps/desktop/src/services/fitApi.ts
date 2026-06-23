import { requestJson } from "./apiClient";
import type { FitReport } from "../types/workflow";

type FitAnalysisInput = {
  job_description: unknown;
  profile: unknown;
  projects: unknown[];
  experience: unknown[];
};

type FitAnalysisResponse = {
  report: FitReport;
};

export function runFitAnalysis(chatId: string, input: FitAnalysisInput, signal?: AbortSignal): Promise<FitAnalysisResponse> {
  return requestJson<FitAnalysisResponse>(`/api/chats/${chatId}/fit-analysis`, {
    method: "POST",
    body: input,
    signal,
  });
}

export function listFitReports(chatId: string): Promise<FitReport[]> {
  return requestJson<FitReport[]>(`/api/chats/${chatId}/fit-analysis`);
}
