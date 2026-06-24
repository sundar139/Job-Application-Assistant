export type ValidationWarning = {
  check_id?: string;
  status?: string;
  risk_level?: string;
  message: string;
  recommended_fix?: string;
};

export type ResumeContent = Record<string, unknown>;
export type CoverLetterContent = Record<string, unknown>;

export type RenderingArtifact = {
  artifact: {
    artifact_id: string;
    artifact_type: "resume" | "cover_letter";
    chat_id: string | null;
    tex_path: string;
    pdf_path: string | null;
    log_path: string | null;
    page_count: number | null;
    compile_success: boolean;
    validation_status: string;
    warnings: Array<{ code: string; message: string }>;
    errors: Array<{ code: string; message: string }>;
    created_at: string | null;
  };
  compile_result: {
    success: boolean;
    compiler: string | null;
    tex_path: string | null;
    pdf_path: string | null;
    log_path: string | null;
    stdout: string;
    stderr: string;
    errors: Array<{ code: string; message: string }>;
    warnings: Array<{ code: string; message: string }>;
    duration_ms: number;
  };
};
