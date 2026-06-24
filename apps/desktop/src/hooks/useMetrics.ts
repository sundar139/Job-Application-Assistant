import { useCallback, useEffect, useState } from "react";

import { describeApiError } from "../services/apiClient";
import { getMetricsSummary } from "../services/metricsApi";
import type { DashboardFilter } from "../types/dashboard";
import type { MetricSummary } from "../types/metrics";

export function useMetrics(filters: DashboardFilter = {}) {
  const [summaries, setSummaries] = useState<MetricSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await getMetricsSummary(filters);
      setSummaries(result);
    } catch (err) {
      setError(describeApiError(err));
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  return { summaries, loading, error, refresh };
}
