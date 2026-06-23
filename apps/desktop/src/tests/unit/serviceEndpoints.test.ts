import { beforeEach, describe, expect, it, vi } from "vitest";

import { listChats } from "../../services/chatApi";
import { uploadDocument } from "../../services/documentApi";
import { runExtraction } from "../../services/extractionApi";
import { runFitAnalysis } from "../../services/fitApi";
import { generateResumeForChat } from "../../services/resumeApi";
import { generateCoverLetterForChat } from "../../services/coverLetterApi";
import { renderApplication } from "../../services/renderingApi";

function jsonResponse(body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status: 200,
    headers: { "content-type": "application/json" },
  });
}

describe("service endpoint wiring", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.stubEnv("VITE_BACKEND_URL", "http://127.0.0.1:8000");
  });

  it("calls chats endpoint", async () => {
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(jsonResponse([]));
    await listChats();
    expect(fetchSpy).toHaveBeenCalledWith("http://127.0.0.1:8000/api/chats", expect.any(Object));
  });

  it("calls document upload endpoint", async () => {
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(jsonResponse({ id: "doc-1" }));
    const file = new File(["jd"], "jd.md", { type: "text/markdown" });
    await uploadDocument("chat-1", file, "job_description");
    expect(fetchSpy.mock.calls[0]?.[0]).toBe("http://127.0.0.1:8000/api/chats/chat-1/documents");
  });

  it("calls extraction endpoint", async () => {
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(jsonResponse({}));
    await runExtraction("chat-1", {});
    expect(fetchSpy.mock.calls[0]?.[0]).toBe("http://127.0.0.1:8000/api/chats/chat-1/extraction/run");
  });

  it("calls fit endpoint", async () => {
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(jsonResponse({ report: {} }));
    await runFitAnalysis("chat-1", { job_description: {}, profile: {}, projects: [], experience: [] });
    expect(fetchSpy.mock.calls[0]?.[0]).toBe("http://127.0.0.1:8000/api/chats/chat-1/fit-analysis");
  });

  it("calls resume endpoint", async () => {
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(jsonResponse({}));
    await generateResumeForChat("chat-1");
    expect(fetchSpy.mock.calls[0]?.[0]).toBe("http://127.0.0.1:8000/api/chats/chat-1/resume/generate");
  });

  it("calls cover letter endpoint", async () => {
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(jsonResponse({}));
    await generateCoverLetterForChat("chat-1");
    expect(fetchSpy.mock.calls[0]?.[0]).toBe("http://127.0.0.1:8000/api/chats/chat-1/cover-letter/generate");
  });

  it("calls rendering endpoint", async () => {
    const fetchSpy = vi.spyOn(global, "fetch").mockResolvedValueOnce(jsonResponse({}));
    await renderApplication("chat-1");
    expect(fetchSpy.mock.calls[0]?.[0]).toBe("http://127.0.0.1:8000/api/chats/chat-1/render/application");
  });
});
