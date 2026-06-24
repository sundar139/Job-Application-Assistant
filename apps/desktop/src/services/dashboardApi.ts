import { requestJson } from "./apiClient";
import type {
  ClaimRisk,
  DashboardFilter,
  DashboardSnapshot,
  EvidenceTrace,
  RegressionLogSummary,
} from "../types/dashboard";
import type { QualityMetricSet } from "../types/metrics";

export function buildFilterQuery(filters: DashboardFilter): string {
  const params = new URLSearchParams();
  const entries: Array<[string, string | null | undefined]> = [
    ["date_from", filters.date_from],
    ["date_to", filters.date_to],
    ["company", filters.company],
    ["job_title", filters.job_title],
    ["score_band", filters.score_band],
    ["status", filters.status],
    ["stage", filters.stage],
  ];
  for (const [key, value] of entries) {
    if (value) {
      params.append(key, value);
    }
  }
  const query = params.toString();
  return query ? `?${query}` : "";
}

export function getDashboardSummary(
  filters: DashboardFilter = {},
  signal?: AbortSignal,
): Promise<DashboardSnapshot> {
  return requestJson<DashboardSnapshot>(`/api/dashboard/summary${buildFilterQuery(filters)}`, {
    signal,
  });
}

export function getDashboardQuality(
  filters: DashboardFilter = {},
  signal?: AbortSignal,
): Promise<QualityMetricSet> {
  return requestJson<QualityMetricSet>(`/api/dashboard/quality${buildFilterQuery(filters)}`, {
    signal,
  });
}

export function getClaimRisks(
  riskLevel?: string,
  signal?: AbortSignal,
): Promise<ClaimRisk[]> {
  const query = riskLevel ? `?risk_level=${encodeURIComponent(riskLevel)}` : "";
  return requestJson<ClaimRisk[]>(`/api/dashboard/claim-risks${query}`, { signal });
}

export function getRegressionLog(signal?: AbortSignal): Promise<RegressionLogSummary> {
  return requestJson<RegressionLogSummary>(`/api/dashboard/regression-log`, { signal });
}

export function getChatEvidenceTraces(
  chatId: string,
  fieldPath?: string,
  signal?: AbortSignal,
): Promise<EvidenceTrace[]> {
  const query = fieldPath ? `?field_path=${encodeURIComponent(fieldPath)}` : "";
  return requestJson<EvidenceTrace[]>(`/api/chats/${chatId}/evidence-traces${query}`, {
    signal,
  });
}

export function getChatClaimRisks(
  chatId: string,
  signal?: AbortSignal,
): Promise<ClaimRisk[]> {
  return requestJson<ClaimRisk[]>(`/api/chats/${chatId}/claim-risks`, { signal });
}
