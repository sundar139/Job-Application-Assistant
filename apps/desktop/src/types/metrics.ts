export type QualityMetric = {
  name: string;
  value: number | null;
  unit: string;
  sample_size: number;
  available: boolean;
  warning: string | null;
};

export type QualityMetricSet = Record<string, QualityMetric>;

export type MetricSummary = {
  metric_name: string;
  stage: string | null;
  count: number;
  value: number | null;
  unit: string;
  success_count: number;
  warning_count: number;
  failed_count: number;
  warnings: string[];
};

export type EvaluationMetric = {
  id: string | null;
  chat_id: string | null;
  application_id: string | null;
  stage: string;
  metric_name: string;
  metric_value: number | null;
  metric_unit: string;
  status: string;
  duration_ms: number | null;
  warning_count: number;
  unsupported_claim_count: number;
  validation_error_count: number;
  payload_json: string | null;
  created_at: string | null;
};

export const QUALITY_METRIC_NAMES: string[] = [
  "jd_parsing_accuracy",
  "profile_extraction_accuracy",
  "fit_score_consistency",
  "unsupported_claim_rate",
  "hallucination_rate",
  "resume_compile_success_rate",
  "cover_letter_compile_success_rate",
  "one_page_success_rate",
  "ats_keyword_coverage",
  "project_selection_relevance",
  "user_edit_rate",
  "time_to_generate_application_package",
  "validation_warning_frequency",
  "latex_compile_error_frequency",
  "cross_document_consistency_score",
];

export const QUALITY_METRIC_LABELS: Record<string, string> = {
  jd_parsing_accuracy: "JD parsing accuracy",
  profile_extraction_accuracy: "Profile extraction accuracy",
  fit_score_consistency: "Fit score consistency",
  unsupported_claim_rate: "Unsupported claim rate",
  hallucination_rate: "Hallucination rate",
  resume_compile_success_rate: "Résumé compile success",
  cover_letter_compile_success_rate: "Cover letter compile success",
  one_page_success_rate: "One-page success rate",
  ats_keyword_coverage: "ATS keyword coverage",
  project_selection_relevance: "Project selection relevance",
  user_edit_rate: "User edit rate",
  time_to_generate_application_package: "Time to generate package",
  validation_warning_frequency: "Validation warning frequency",
  latex_compile_error_frequency: "LaTeX compile error frequency",
  cross_document_consistency_score: "Cross-document consistency",
};
