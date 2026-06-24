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

    return json(route, {}, 200);
  });
}
