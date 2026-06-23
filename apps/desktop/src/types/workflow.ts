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
  overall_score: number;
  score_label: string;
  cover_letter_generation_allowed?: boolean;
  [key: string]: unknown;
};

export type WorkflowStatus = "pending" | "running" | "success" | "blocked" | "failed";
