import { useCallback, useEffect } from "react";

import { describeApiError } from "../services/apiClient";
import { getDashboardSummary } from "../services/dashboardApi";
import { useDashboardStore } from "../stores/dashboardStore";
import type { DashboardFilter } from "../types/dashboard";

export function useDashboard() {
  const {
    snapshot,
    filters,
    loading,
    error,
    setSnapshot,
    setFilters,
    updateFilter,
    resetFilters,
    setLoading,
    setError,
  } = useDashboardStore();

  const refresh = useCallback(
    async (override?: DashboardFilter) => {
      setLoading(true);
      setError(null);
      try {
        const snapshot = await getDashboardSummary(override ?? filters);
        setSnapshot(snapshot);
      } catch (err) {
        setError(describeApiError(err));
      } finally {
        setLoading(false);
      }
    },
    [filters, setError, setLoading, setSnapshot],
  );

  useEffect(() => {
    void refresh(filters);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [
    filters.company,
    filters.job_title,
    filters.score_band,
    filters.status,
    filters.stage,
    filters.date_from,
    filters.date_to,
  ]);

  return {
    snapshot,
    filters,
    loading,
    error,
    refresh,
    setFilters,
    updateFilter,
    resetFilters,
  };
}
