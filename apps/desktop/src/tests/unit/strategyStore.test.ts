import { beforeEach, describe, expect, it } from "vitest";

import { useStrategyStore } from "../../stores/strategyStore";
import type { StrategyPackage } from "../../types/strategy";

function buildPackage(): StrategyPackage {
  return {
    chat_id: "chat-1",
    company_name: "Pond & Company",
    job_title: "AI Engineer",
    overall_score: 80,
    score_band: "good_fit",
    selected_project_names: ["A", "B", "C", "D"],
    application_strategy: {
      fit_summary: "summary",
      application_recommendation: "apply",
      positioning_statement: "position",
      strengths_to_emphasize: [],
      risks_and_gaps: [],
      submission_plan: [],
      follow_up_plan: [],
      networking_plan_summary: "net",
      materials_checklist: [],
      timeline: "soon",
      warnings: [],
    },
    interview_prep: {
      likely_screening_questions: [],
      technical_questions: [],
      behavioral_questions: [],
      project_deep_dive_questions: [],
      company_role_questions: [],
      answer_talking_points: [],
      risk_questions: [],
      questions_to_ask_interviewer: [],
      preparation_checklist: [],
    },
    emails: [
      {
        email_type: "application_submission",
        subject: "Application",
        greeting: "Hi",
        body: "body",
        closing: "Regards",
        placeholders: [],
        company_name: "Pond & Company",
        job_title: "AI Engineer",
        selected_project_names: [],
        validation_result: { is_valid: true, checks: [], warnings: [] },
        word_count: 1,
      },
    ],
    networking_strategy: {
      company_name: "Pond & Company",
      job_title: "AI Engineer",
      who_to_search_for: [],
      search_queries: [],
      priority_order: [],
      message_templates: [],
      follow_up_timeline: [],
      contact_tracking_checklist: [],
      warnings: [],
    },
    warnings: [],
  };
}

describe("strategyStore", () => {
  beforeEach(() => {
    useStrategyStore.getState().loadForChat(null);
  });

  it("resets state when switching chats", () => {
    useStrategyStore.getState().loadForChat("chat-1");
    useStrategyStore.getState().setStrategyPackage(buildPackage());
    expect(useStrategyStore.getState().emails).toHaveLength(1);

    useStrategyStore.getState().loadForChat("chat-2");
    expect(useStrategyStore.getState().strategyPackage).toBeNull();
    expect(useStrategyStore.getState().emails).toHaveLength(0);
  });

  it("derives emails from the package", () => {
    useStrategyStore.getState().loadForChat("chat-3");
    useStrategyStore.getState().setStrategyPackage(buildPackage());
    expect(useStrategyStore.getState().emails[0]?.email_type).toBe("application_submission");
  });
});
