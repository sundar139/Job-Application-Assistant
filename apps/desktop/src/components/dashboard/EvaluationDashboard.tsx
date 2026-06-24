import { useDashboard } from "../../hooks/useDashboard";
import { ErrorBanner } from "../common/ErrorBanner";
import { ApplicationHistoryAnalytics } from "./ApplicationHistoryAnalytics";
import { AtsCoverageDashboard } from "./AtsCoverageDashboard";
import { ClaimRiskDashboard } from "./ClaimRiskDashboard";
import { CompileStatsPanel } from "./CompileStatsPanel";
import { DashboardFilters } from "./DashboardFilters";
import { EvidenceTracePanel } from "./EvidenceTracePanel";
import { FitScoreAnalytics } from "./FitScoreAnalytics";
import { MetricGrid } from "./MetricGrid";
import { QualityTrendPanel } from "./QualityTrendPanel";
import { RegressionLogPanel } from "./RegressionLogPanel";

export function EvaluationDashboard(): JSX.Element {
  const dashboard = useDashboard();
  const snapshot = dashboard.snapshot;

  return (
    <section className="space-y-4" aria-label="Evaluation dashboard">
      <div className="flex items-center justify-between gap-2">
        <h2 className="text-sm font-semibold text-slate-100">Evaluation dashboard</h2>
        <button
          type="button"
          className="rounded-md bg-surface-muted px-3 py-1.5 text-xs font-medium text-slate-100 hover:bg-surface-border"
          onClick={() => void dashboard.refresh()}
          disabled={dashboard.loading}
        >
          {dashboard.loading ? "Refreshing…" : "Refresh"}
        </button>
      </div>

      {dashboard.error ? <ErrorBanner message={dashboard.error} /> : null}

      <DashboardFilters
        filters={dashboard.filters}
        onChange={dashboard.updateFilter}
        onReset={dashboard.resetFilters}
      />

      {!snapshot ? (
        <p className="text-xs text-slate-400">
          {dashboard.loading ? "Loading metrics…" : "No dashboard data available."}
        </p>
      ) : (
        <div className="space-y-4">
          {snapshot.warnings.length > 0 ? (
            <div className="rounded-md border border-amber-700/50 bg-amber-950/20 px-3 py-2 text-[11px] text-amber-100">
              {snapshot.warnings.length} metric warning(s). Metrics without enough data show
              “Not enough data”.
            </div>
          ) : null}

          <MetricGrid quality={snapshot.quality_metrics} />
          <CompileStatsPanel quality={snapshot.quality_metrics} />
          <AtsCoverageDashboard quality={snapshot.quality_metrics} />
          <FitScoreAnalytics history={snapshot.application_history} />
          <ApplicationHistoryAnalytics history={snapshot.application_history} />
          <ClaimRiskDashboard claimRisks={snapshot.claim_risks} />
          <EvidenceTracePanel traces={snapshot.evidence_traces} />
          <QualityTrendPanel summaries={snapshot.metric_summaries} />
          <RegressionLogPanel summary={snapshot.regression_log_summary} />
        </div>
      )}
    </section>
  );
}
