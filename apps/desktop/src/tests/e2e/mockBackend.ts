import type { Page, Route } from "@playwright/test";

type Chat = {
  id: string;
  company_name: string | null;
  job_title: string | null;
  status: string;
  notes: string | null;
  created_at: string;
  updated_at: string;
  fit_score?: number | null;
};

export type MockOptions = {
  chats?: Chat[];
  fitAllowed?: boolean;
  overallScore?: number;
  pdfAvailable?: boolean;
  resumeContent?: Record<string, unknown> | null;
};

const DEFAULT_SETTINGS = {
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

function json(route: Route, body: unknown, status = 200): Promise<void> {
  return route.fulfill({
    status,
    contentType: "application/json",
    body: JSON.stringify(body),
  });
}

/**
 * Installs an in-browser mock of the backend API for renderer E2E. State is held
 * in closures so creates, updates, and settings saves survive within a page session.
 */
export async function installBackendMock(page: Page, options: MockOptions = {}): Promise<void> {
  const chats: Chat[] = [...(options.chats ?? [])];
  let settings = structuredClone(DEFAULT_SETTINGS);
  const score = options.overallScore ?? (options.fitAllowed === false ? 42 : 82);
  const generationAllowed = options.fitAllowed ?? true;
  const pdfAvailable = options.pdfAvailable ?? false;
  const resumeContent = options.resumeContent ?? { summary: "Generated résumé summary", bullets: ["A", "B"] };

  let counter = 0;
  const nextId = (prefix: string) => `${prefix}-${(counter += 1)}`;

  const COMPANY = "Pond & Company";
  const TITLE = "AI Engineer";
  const SELECTED_PROJECTS = [
    "Claims Triage Copilot",
    "Contract Intelligence Assistant",
    "Incident Narrative Analyzer",
    "Interview Prep Knowledge Graph",
  ];
  const EMAIL_BODY = Array(8)
    .fill(
      `I am applying for the ${TITLE} role at ${COMPANY} and I am excited to contribute reliably.`,
    )
    .join(" ");
  const EMAIL_WORD_COUNT = EMAIL_BODY.split(/\s+/).filter(Boolean).length;

  const buildEmail = (type: string) => ({
    email_type: type,
    subject: `Application: ${TITLE} at Pond`,
    greeting: "Dear [Hiring Manager Name],",
    body: EMAIL_BODY,
    closing: "Best regards,\n[Your Name]",
    placeholders: ["[Hiring Manager Name]", "[Your Name]"],
    company_name: COMPANY,
    job_title: TITLE,
    selected_project_names: [...SELECTED_PROJECTS],
    validation_result: { is_valid: true, checks: [], warnings: [] },
    word_count: EMAIL_WORD_COUNT,
    generated_at: null,
  });

  const allowedEmailTypes = [
    "application_submission",
    "recruiter_follow_up",
    "networking",
    "referral_request",
    "alumni_outreach",
    "hiring_manager_outreach",
    "interview_thank_you",
    "application_status_follow_up",
  ];
  const lowFitEmailTypes = ["networking", "alumni_outreach"];
  const emailTypes = generationAllowed ? allowedEmailTypes : lowFitEmailTypes;

  const networkingStrategy = {
    company_name: COMPANY,
    job_title: TITLE,
    who_to_search_for: ["Recruiter at the company", "Hiring manager", "Alumni"],
    search_queries: [
      {
        query: `site:linkedin.com/in "${COMPANY}" "Recruiter" "${TITLE}"`,
        category: "recruiter",
        rationale: "Find recruiters at the company.",
      },
      {
        query: `site:linkedin.com/in "${COMPANY}" "Talent Acquisition"`,
        category: "talent_acquisition",
        rationale: "Find talent acquisition partners.",
      },
    ],
    priority_order: ["recruiter", "talent_acquisition", "hiring_manager"],
    message_templates: [
      { template_type: "connection_request", subject: null, body: "Hi [Contact Name], ..." },
    ],
    follow_up_timeline: [
      { timing: "Day 0", action: "Send the initial message." },
      { timing: "Day 3", action: "Send a gentle follow-up." },
      { timing: "Day 7", action: "Send a final follow-up." },
    ],
    contact_tracking_checklist: ["Record each contact you find."],
    warnings: ["Manual search only. Do not scrape or automate LinkedIn."],
    chat_id: chats[0]?.id ?? null,
    generated_at: null,
  };

  const strategyPackage = {
    chat_id: chats[0]?.id ?? null,
    company_name: COMPANY,
    job_title: TITLE,
    overall_score: score,
    score_band: generationAllowed ? "good_fit" : "low_fit",
    selected_project_names: [...SELECTED_PROJECTS],
    application_strategy: {
      fit_summary: generationAllowed
        ? "Good fit for the role."
        : "Below the application threshold.",
      application_recommendation: generationAllowed ? "apply" : "do_not_apply_upskill_first",
      positioning_statement: "Position around your strongest selected projects.",
      strengths_to_emphasize: ["Strong delivery track record"],
      risks_and_gaps: generationAllowed ? [] : ["Close gap: Kubernetes"],
      submission_plan: generationAllowed
        ? ["Attach resume and cover letter."]
        : ["Do not submit an application yet."],
      follow_up_plan: ["Follow up after a week."],
      networking_plan_summary: "Use manual search to find recruiters and the hiring team.",
      materials_checklist: ["Tailored resume"],
      timeline: "One to two weeks.",
      warnings: generationAllowed ? [] : ["Fit score is below 60."],
    },
    interview_prep: {
      likely_screening_questions: ["Tell me about your background."],
      technical_questions: ["How would you build an LLM workflow?"],
      behavioral_questions: ["Tell me about a tight deadline."],
      project_deep_dive_questions: SELECTED_PROJECTS.map((name) => `Walk me through ${name}.`),
      company_role_questions: [`How does this ${TITLE} role help ${COMPANY}?`],
      answer_talking_points: ["Anchor answers in the selected projects."],
      risk_questions: generationAllowed
        ? ["Where is your steepest learning curve?"]
        : ["How would you handle a requirement around Kubernetes?"],
      questions_to_ask_interviewer: ["What does success look like in 90 days?"],
      preparation_checklist: ["Review the job description."],
    },
    emails: emailTypes.map(buildEmail),
    networking_strategy: networkingStrategy,
    warnings: generationAllowed ? [] : ["Fit score is below 60."],
    generated_at: null,
  };

  const contacts: Array<Record<string, unknown>> = [];

  const QUALITY_METRIC_NAMES = [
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

  const qualityMetrics: Record<string, unknown> = {};
  for (const name of QUALITY_METRIC_NAMES) {
    const unavailable = name === "fit_score_consistency";
    qualityMetrics[name] = {
      name,
      value: unavailable ? null : 80,
      unit: "percent",
      sample_size: unavailable ? 0 : 5,
      available: !unavailable,
      warning: unavailable ? "Needs more pipeline runs" : null,
    };
  }

  const sampleClaimRisk = {
    claim_text: "Reduced inference latency by 47% across production services.",
    risk_level: "high",
    reason: "Unsupported metric '47%'",
    recommended_fix: "Remove the unsupported metric or cite supporting evidence.",
    evidence_sources: [],
    source_field: "projects[0].bullets[0]",
    artifact_type: "resume_bullet",
    chat_id: chats[0]?.id ?? null,
  };

  const sampleEvidenceTrace = {
    artifact_id: null,
    chat_id: chats[0]?.id ?? null,
    artifact_type: "project_bullet",
    field_path: "projects[0].bullets[0]",
    generated_text: "Built retrieval augmented generation endpoints.",
    sources: [
      {
        source_filename: "Projects.md",
        source_kind: "projects",
        source_section: "source_descriptions",
        evidence_text: "Built retrieval augmented generation endpoints.",
        character_start: null,
        character_end: null,
      },
    ],
    risk_level: null,
    warning: null,
  };

  const dashboardSnapshot = {
    generated_at: "2026-06-24T00:00:00Z",
    filters: {},
    metric_summaries: [
      {
        metric_name: "resume_compile",
        stage: "latex_rendering",
        count: 2,
        value: 1,
        unit: "bool",
        success_count: 1,
        warning_count: 0,
        failed_count: 1,
        warnings: [],
      },
    ],
    quality_metrics: qualityMetrics,
    claim_risks: [sampleClaimRisk],
    evidence_traces: [sampleEvidenceTrace],
    application_history: {
      total_chats: 1,
      total_applications: 0,
      status_counts: { draft: 1 },
      score_band_counts: [{ score_band: "good_fit", count: 1 }],
      items: [
        {
          chat_id: chats[0]?.id ?? "chat",
          company: "Pond & Company",
          job_title: "AI Engineer",
          status: "draft",
          overall_score: 80,
          score_band: "good_fit",
          generated_artifact_count: 2,
          created_at: "2026-06-24T00:00:00Z",
        },
      ],
    },
    regression_log_summary: {
      total_entries: 1,
      complete_entries: 1,
      entries: [
        {
          title: "A documented regression",
          mistake: "Something broke.",
          root_cause: "A wiring mistake.",
          fix: "Rewired and tested.",
          regression: "Added a regression test.",
          lesson: "Wire carefully.",
          prevention: "Review after refactors.",
          is_complete: true,
        },
      ],
      warnings: [],
    },
    warnings: ["fit_score_consistency: Not enough data"],
  };

  const fitReport = {
    overall_score: score,
    score_band: generationAllowed ? "good_fit" : "low_fit",
    recommendation: generationAllowed ? "apply" : "upskill_first",
    resume_generation_allowed: generationAllowed,
    cover_letter_generation_allowed: generationAllowed,
    strengths: ["Strong distributed systems background"],
    critical_gaps: generationAllowed ? [] : ["Missing Kubernetes experience"],
    reality_check: "Assessment summary",
    action_plan: generationAllowed ? [] : ["Complete a Kubernetes course"],
    top_project_candidates: [{ project_name: "Realtime ranking", ranking_reason: "Relevant" }],
  };

  const renderArtifact = (type: "resume" | "cover_letter") => ({
    artifact: {
      artifact_id: nextId("art"),
      artifact_type: type,
      chat_id: chats[0]?.id ?? null,
      tex_path: "/data/generated/a.tex",
      pdf_path: pdfAvailable ? "/data/generated/a.pdf" : null,
      log_path: null,
      page_count: pdfAvailable ? 1 : null,
      compile_success: pdfAvailable,
      validation_status: "valid",
      warnings: [{ code: "one_page", message: "Résumé fits on one page" }],
      errors: [],
      created_at: null,
    },
    compile_result: {
      success: pdfAvailable,
      compiler: pdfAvailable ? "tectonic" : null,
      tex_path: "/data/generated/a.tex",
      pdf_path: pdfAvailable ? "/data/generated/a.pdf" : null,
      log_path: null,
      stdout: "",
      stderr: "",
      errors: [],
      warnings: [],
      duration_ms: 5,
    },
  });

  // Intercept the health poll so the backend-status banner stays deterministic.
  // Without this, useBackendStatus makes a real cross-origin call to the
  // configured backend URL, and a transient "offline" banner (role="alert")
  // can appear depending on whether a real backend happens to be running.
  await page.route(/\/health$/, (route) => json(route, { status: "ok", service: "mock" }));

  await page.route(/\/api\/.*/, async (route) => {
    const request = route.request();
    const method = request.method();
    const path = new URL(request.url()).pathname;

    if (path === "/api/chats" && method === "GET") {
      return json(route, chats);
    }
    if (path === "/api/chats" && method === "POST") {
      const now = new Date().toISOString();
      const chat: Chat = {
        id: nextId("chat"),
        company_name: null,
        job_title: null,
        status: "draft",
        notes: null,
        created_at: now,
        updated_at: now,
      };
      chats.unshift(chat);
      return json(route, chat, 201);
    }
    const patchMatch = path.match(/^\/api\/chats\/([^/]+)$/);
    if (patchMatch && method === "PATCH") {
      const body = JSON.parse(request.postData() ?? "{}");
      const chat = chats.find((item) => item.id === patchMatch[1]);
      const updated = { ...(chat ?? {}), ...body, id: patchMatch[1] } as Chat;
      if (chat) {
        Object.assign(chat, updated);
      }
      return json(route, updated);
    }
    if (patchMatch && method === "DELETE") {
      const index = chats.findIndex((item) => item.id === patchMatch[1]);
      if (index >= 0) {
        chats.splice(index, 1);
      }
      return route.fulfill({ status: 204, body: "" });
    }
    if (/\/messages$/.test(path)) {
      if (method === "GET") {
        return json(route, []);
      }
      return json(route, { id: nextId("msg"), chat_id: "c", role: "user", content: "hi", created_at: "", updated_at: "" }, 201);
    }
    if (/\/documents$/.test(path) && method === "POST") {
      return json(
        route,
        {
          id: nextId("doc"),
          chat_id: chats[0]?.id ?? null,
          original_filename: "upload.md",
          stored_filename: "stored.md",
          storage_path: "/data/storage/stored.md",
          content_type: "text/markdown",
          size_bytes: 12,
          sha256: "abc",
          document_kind: "job_description",
          created_at: "",
          text_preview: "Senior AI Engineer at Pond",
        },
        201,
      );
    }
    if (/\/extraction\/run$/.test(path) && method === "POST") {
      return json(route, {
        job_description: { company_name: "Pond", job_title: "AI Engineer" },
        profile: {},
        projects: [],
        experience: [],
      });
    }
    if (/\/fit-analysis$/.test(path) && method === "POST") {
      return json(route, { report: fitReport });
    }
    if (/\/resume\/generate$/.test(path) && method === "POST") {
      return json(route, { content: resumeContent });
    }
    if (/\/resume\/latest$/.test(path) && method === "GET") {
      return resumeContent ? json(route, resumeContent) : json(route, { detail: "not found" }, 404);
    }
    if (/\/cover-letter\/generate$/.test(path) && method === "POST") {
      return json(route, { content: { greeting: "Dear team" } });
    }
    if (/\/cover-letter\/latest$/.test(path) && method === "GET") {
      return json(route, { greeting: "Dear team" });
    }
    if (/\/render\/application$/.test(path) && method === "POST") {
      return json(route, { resume: renderArtifact("resume"), cover_letter: renderArtifact("cover_letter") });
    }
    if (/\/artifacts$/.test(path) && method === "GET") {
      return json(route, [renderArtifact("resume"), renderArtifact("cover_letter")]);
    }
    if (path === "/api/settings" && method === "GET") {
      return json(route, settings);
    }
    if (path === "/api/settings" && method === "PUT") {
      settings = JSON.parse(request.postData() ?? "{}");
      return json(route, settings);
    }
    if (/^\/api\/(memories|notes|references)$/.test(path)) {
      return method === "GET" ? json(route, []) : json(route, { id: nextId("item") }, 201);
    }

    if (path === "/api/dashboard/summary" && method === "GET") {
      return json(route, dashboardSnapshot);
    }
    if (path === "/api/dashboard/quality" && method === "GET") {
      return json(route, qualityMetrics);
    }
    if (path === "/api/dashboard/claim-risks" && method === "GET") {
      return json(route, [sampleClaimRisk]);
    }
    if (path === "/api/dashboard/regression-log" && method === "GET") {
      return json(route, dashboardSnapshot.regression_log_summary);
    }
    if (path === "/api/metrics/summary" && method === "GET") {
      return json(route, dashboardSnapshot.metric_summaries);
    }
    if (/\/chats\/[^/]+\/claim-risks$/.test(path) && method === "GET") {
      return json(route, [sampleClaimRisk]);
    }
    if (/\/chats\/[^/]+\/evidence-traces$/.test(path) && method === "GET") {
      return json(route, [sampleEvidenceTrace]);
    }

    if (/\/strategy\/generate$/.test(path) && method === "POST") {
      return json(route, {
        blocked: false,
        reason: null,
        strategy_package: strategyPackage,
        warnings: strategyPackage.warnings,
      });
    }
    if (/\/strategy\/latest$/.test(path) && method === "GET") {
      return json(route, { detail: "not found" }, 404);
    }
    if (/\/networking\/generate$/.test(path) && method === "POST") {
      return json(route, networkingStrategy);
    }
    if (/\/networking\/latest$/.test(path) && method === "GET") {
      return json(route, { detail: "not found" }, 404);
    }

    const contactsMatch = path.match(/^\/api\/chats\/([^/]+)\/contacts$/);
    if (contactsMatch && method === "GET") {
      return json(route, contacts);
    }
    if (contactsMatch && method === "POST") {
      const body = JSON.parse(request.postData() ?? "{}");
      const now = new Date().toISOString();
      const contact = {
        id: nextId("contact"),
        chat_id: contactsMatch[1],
        name: body.name ?? null,
        company: body.company,
        role_or_title: body.role_or_title ?? null,
        source: body.source ?? "manual_search",
        priority: body.priority ?? "medium",
        status: body.status ?? "to_find",
        search_query_used: body.search_query_used ?? null,
        linkedin_url: body.linkedin_url ?? null,
        email: body.email ?? null,
        notes: body.notes ?? null,
        last_contacted_at: null,
        next_follow_up_at: body.next_follow_up_at ?? null,
        created_at: now,
        updated_at: now,
      };
      contacts.push(contact);
      return json(route, contact, 201);
    }

    const contactItemMatch = path.match(/^\/api\/contacts\/([^/]+)$/);
    if (contactItemMatch && method === "PATCH") {
      const body = JSON.parse(request.postData() ?? "{}");
      const contact = contacts.find((item) => item.id === contactItemMatch[1]);
      if (!contact) {
        return json(route, { detail: "Contact not found" }, 404);
      }
      Object.assign(contact, body);
      if (body.status === "contacted" && !contact.last_contacted_at) {
        contact.last_contacted_at = new Date().toISOString();
      }
      return json(route, contact);
    }
    if (contactItemMatch && method === "DELETE") {
      const index = contacts.findIndex((item) => item.id === contactItemMatch[1]);
      if (index >= 0) {
        contacts.splice(index, 1);
      }
      return route.fulfill({ status: 204, body: "" });
    }

    return json(route, {}, 200);
  });
}
