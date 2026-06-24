import { requestJson } from "./apiClient";
import { buildFilterQuery } from "./dashboardApi";
import type { DashboardFilter } from "../types/dashboard";
import type { EvaluationMetric, MetricSummary } from "../types/metrics";

export function getMetricsSummary(
  filters: DashboardFilter = {},
  signal?: AbortSignal,
): Promise<MetricSummary[]> {
  return requestJson<MetricSummary[]>(`/api/metrics/summary${buildFilterQuery(filters)}`, {
    signal,
  });
}

export function listChatMetrics(
  chatId: string,
  signal?: AbortSignal,
): Promise<EvaluationMetric[]> {
  return requestJson<EvaluationMetric[]>(`/api/chats/${chatId}/metrics`, { signal });
}
