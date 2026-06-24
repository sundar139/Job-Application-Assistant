export type DocumentMetadata = {
  id: string;
  chat_id: string | null;
  original_filename: string;
  stored_filename: string;
  storage_path: string;
  content_type: string | null;
  size_bytes: number;
  sha256: string;
  document_kind: string | null;
  created_at: string;
  text_preview: string;
};

export type StructuredExtraction = {
  job_description: unknown;
  profile: unknown;
  projects: unknown[];
  experience: unknown[];
};

export type FitReport = {
  id?: string | null;
  chat_id?: string | null;
  overall_score: number;
  score_band: "low_fit" | "borderline_fit" | "good_fit" | "strong_fit";
  recommendation: string;
  resume_generation_allowed: boolean;
  cover_letter_generation_allowed: boolean;
  strengths?: string[];
  critical_gaps?: string[];
  reality_check?: string;
  action_plan?: string[];
  timeline_estimate?: string | null;
  warnings?: string[];
  top_project_candidates?: Array<{ project_name: string; ranking_reason?: string }>;
  [key: string]: unknown;
};

export type WorkflowStatus = "pending" | "running" | "success" | "blocked" | "failed";

export type PipelineStageId =
  | "extraction"
  | "fit"
  | "resume"
  | "cover_letter"
  | "render";

export type DocumentKind =
  | "job_description"
  | "resume"
  | "projects"
  | "experience"
  | "resume_template"
  | "cover_letter_template"
  | "other";

export type UploadStatus = "pending" | "uploading" | "uploaded" | "failed";

export type UploadedFile = {
  /** Stable local identifier for list rendering. */
  localId: string;
  documentId: string | null;
  filename: string;
  kind: DocumentKind;
  uploadStatus: UploadStatus;
  extractionStatus: WorkflowStatus;
  textPreview: string;
  error: string | null;
};

export type StageState = {
  status: WorkflowStatus;
  message: string | null;
};
