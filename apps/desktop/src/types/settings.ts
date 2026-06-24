export type SavedMemories = {
  preferred_resume_style: string;
  target_roles: string[];
  location_preferences: string[];
  work_authorization_wording: string;
  preferred_project_ordering: string;
  tone_preferences: string;
  default_output_mode: string;
};

export type ModelSettings = {
  jd_parser_model: string;
  fit_scorer_model: string;
  resume_generator_model: string;
  cover_letter_generator_model: string;
  embedding_model: string;
};

export type PdfSettings = {
  resume_template: string;
  cover_letter_template: string;
  enforce_one_page: boolean;
  compile_engine: string;
  font_size_mode: string;
  margin_mode: string;
};

export type AppSettings = {
  saved_memories: SavedMemories;
  model: ModelSettings;
  pdf: PdfSettings;
};

export type Memory = {
  id: string;
  key: string;
  value: string;
};

export type Note = {
  id: string;
  content: string;
};

export type Reference = {
  id: string;
  source_type: string;
  source_value: string;
};

export const DEFAULT_APP_SETTINGS: AppSettings = {
  saved_memories: {
    preferred_resume_style: "",
    target_roles: [],
    location_preferences: [],
    work_authorization_wording: "",
    preferred_project_ordering: "",
    tone_preferences: "",
    default_output_mode: "pdf",
  },
  model: {
    jd_parser_model: "qwen3:8b",
    fit_scorer_model: "deepseek-r1:8b",
    resume_generator_model: "qwen3:8b",
    cover_letter_generator_model: "qwen3:8b",
    embedding_model: "nomic-embed-text",
  },
  pdf: {
    resume_template: "default",
    cover_letter_template: "default",
    enforce_one_page: true,
    compile_engine: "tectonic",
    font_size_mode: "standard",
    margin_mode: "standard",
  },
};
