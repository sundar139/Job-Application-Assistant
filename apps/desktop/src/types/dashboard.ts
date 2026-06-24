import type { MetricSummary, QualityMetricSet } from "./metrics";

export type DashboardFilter = {
  date_from?: string | null;
  date_to?: string | null;
  company?: string | null;
  job_title?: string | null;
  score_band?: string | null;
  status?: string | null;
  stage?: string | null;
};

export type ClaimEvidenceSource = {
  source_kind?: string;
  field_name?: string;
  source_value?: string;
  source_filename?: string | null;
};

export type ClaimRisk = {
  claim_text: string;
  risk_level: "low" | "medium" | "high";
  reason: string;
  recommended_fix: string | null;
  evidence_sources?: ClaimEvidenceSource[];
  source_field: string | null;
  artifact_type: string;
  chat_id: string | null;
};

export type EvidenceTraceSource = {
  source_filename: string | null;
  source_kind: string | null;
  source_section: string | null;
  evidence_text: string;
  character_start: number | null;
  character_end: number | null;
};

export type EvidenceTrace = {
  artifact_id: string | null;
  chat_id: string | null;
  artifact_type: string;
  field_path: string;
  generated_text: string;
  sources: EvidenceTraceSource[];
  risk_level: "low" | "medium" | "high" | null;
  warning: string | null;
};

export type RegressionLogEntry = {
  title: string | null;
  mistake: string | null;
  root_cause: string | null;
  fix: string | null;
  regression: string | null;
  lesson: string | null;
  prevention: string | null;
  is_complete: boolean;
};

export type RegressionLogSummary = {
  total_entries: number;
  complete_entries: number;
  entries: RegressionLogEntry[];
  warnings: string[];
};

export type ScoreBandCount = {
  score_band: string;
  count: number;
};

export type ApplicationHistoryItem = {
  chat_id: string;
  company: string | null;
  job_title: string | null;
  status: string | null;
  overall_score: number | null;
  score_band: string | null;
  generated_artifact_count: number;
  created_at: string | null;
};

export type ApplicationHistory = {
  total_chats: number;
  total_applications: number;
  status_counts: Record<string, number>;
  score_band_counts: ScoreBandCount[];
  items: ApplicationHistoryItem[];
};

export type DashboardSnapshot = {
  generated_at: string;
  filters: DashboardFilter;
  metric_summaries: MetricSummary[];
  quality_metrics: QualityMetricSet;
  claim_risks: ClaimRisk[];
  evidence_traces: EvidenceTrace[];
  application_history: ApplicationHistory;
  regression_log_summary: RegressionLogSummary;
  warnings: string[];
};
