export type EmailValidationCheck = {
  check_id: string;
  status: string;
  risk_level: string;
  message: string;
};

export type EmailValidationResult = {
  is_valid: boolean;
  checks: EmailValidationCheck[];
  warnings: string[];
};

export type EmailContent = {
  email_type: string;
  subject: string;
  greeting: string;
  body: string;
  closing: string;
  placeholders: string[];
  company_name: string;
  job_title: string;
  selected_project_names: string[];
  validation_result: EmailValidationResult;
  word_count: number;
  generated_at?: string | null;
};

export type EmailGenerationResponse = {
  blocked: boolean;
  reason: string | null;
  emails: EmailContent[];
  blocked_email_types: string[];
  warnings: string[];
};

export type ApplicationStrategy = {
  fit_summary: string;
  application_recommendation: string;
  positioning_statement: string;
  strengths_to_emphasize: string[];
  risks_and_gaps: string[];
  submission_plan: string[];
  follow_up_plan: string[];
  networking_plan_summary: string;
  materials_checklist: string[];
  timeline: string;
  warnings: string[];
};

export type InterviewPrep = {
  likely_screening_questions: string[];
  technical_questions: string[];
  behavioral_questions: string[];
  project_deep_dive_questions: string[];
  company_role_questions: string[];
  answer_talking_points: string[];
  risk_questions: string[];
  questions_to_ask_interviewer: string[];
  preparation_checklist: string[];
};

export type StrategyPackage = {
  chat_id: string | null;
  company_name: string;
  job_title: string;
  overall_score: number;
  score_band: string;
  selected_project_names: string[];
  application_strategy: ApplicationStrategy;
  interview_prep: InterviewPrep;
  emails: EmailContent[];
  networking_strategy: import("./networking").NetworkingStrategy;
  warnings: string[];
  generated_at?: string | null;
};

export type StrategyGenerationResponse = {
  blocked: boolean;
  reason: string | null;
  strategy_package: StrategyPackage | null;
  warnings: string[];
};

export function isLowFit(pkg: StrategyPackage | null): boolean {
  if (!pkg) {
    return false;
  }
  return pkg.overall_score < 60 || pkg.score_band === "low_fit";
}
