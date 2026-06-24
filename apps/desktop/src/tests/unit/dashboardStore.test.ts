import { beforeEach, describe, expect, it } from "vitest";

import { useDashboardStore } from "../../stores/dashboardStore";

describe("dashboardStore", () => {
  beforeEach(() => {
    useDashboardStore.getState().resetFilters();
    useDashboardStore.getState().setSnapshot(null);
  });

  it("updates a single filter and clears empty values", () => {
    useDashboardStore.getState().updateFilter("company", "Pond & Company");
    expect(useDashboardStore.getState().filters.company).toBe("Pond & Company");

    useDashboardStore.getState().updateFilter("company", "");
    expect(useDashboardStore.getState().filters.company).toBeUndefined();
  });

  it("resets all filters", () => {
    useDashboardStore.getState().updateFilter("stage", "fit_analysis");
    useDashboardStore.getState().updateFilter("status", "success");
    useDashboardStore.getState().resetFilters();
    expect(useDashboardStore.getState().filters).toEqual({});
  });

  it("stores a snapshot", () => {
    useDashboardStore.getState().setSnapshot({
      generated_at: "2026-06-24T00:00:00Z",
      filters: {},
      metric_summaries: [],
      quality_metrics: {},
      claim_risks: [],
      evidence_traces: [],
      application_history: {
        total_chats: 0,
        total_applications: 0,
        status_counts: {},
        score_band_counts: [],
        items: [],
      },
      regression_log_summary: {
        total_entries: 0,
        complete_entries: 0,
        entries: [],
        warnings: [],
      },
      warnings: [],
    });
    expect(useDashboardStore.getState().snapshot).not.toBeNull();
  });
});
