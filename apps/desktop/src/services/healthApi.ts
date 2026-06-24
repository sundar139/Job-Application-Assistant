import { requestJson } from "./apiClient";

export type HealthStatus = {
  status: string;
  service: string;
  environment: string;
  database: string;
};

export function getHealth(signal?: AbortSignal): Promise<HealthStatus> {
  return requestJson<HealthStatus>("/health", { signal });
}
