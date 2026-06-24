import { act, renderHook } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

const uploadDocument = vi.fn();
const runExtraction = vi.fn();
const runFitAnalysis = vi.fn();
const listMessages = vi.fn();
const updateChat = vi.fn();

vi.mock("../../services/documentApi", () => ({
  uploadDocument: (...args: unknown[]) => uploadDocument(...args),
}));
vi.mock("../../services/extractionApi", () => ({
  runExtraction: (...args: unknown[]) => runExtraction(...args),
}));
vi.mock("../../services/fitApi", () => ({
  runFitAnalysis: (...args: unknown[]) => runFitAnalysis(...args),
  listFitReports: vi.fn(),
}));
vi.mock("../../services/chatApi", () => ({
  listMessages: (...args: unknown[]) => listMessages(...args),
  createMessage: vi.fn(),
  updateChat: (...args: unknown[]) => updateChat(...args),
}));
vi.mock("../../services/resumeApi", () => ({ generateResumeForChat: vi.fn() }));
vi.mock("../../services/coverLetterApi", () => ({ generateCoverLetterForChat: vi.fn() }));
vi.mock("../../services/renderingApi", () => ({ renderApplication: vi.fn() }));

import { useWorkflow } from "../../hooks/useWorkflow";
import { useChatStore } from "../../stores/chatStore";
import { useWorkflowStore } from "../../stores/workflowStore";

let chatCounter = 0;
function freshChatId(): string {
  chatCounter += 1;
  return `chat-${chatCounter}`;
}

beforeEach(() => {
  useWorkflowStore.setState({ chatId: null });
  useWorkflowStore.getState().reset();
  uploadDocument.mockReset();
  runExtraction.mockReset();
  runFitAnalysis.mockReset();
  updateChat.mockReset();
  listMessages.mockReset();
  listMessages.mockResolvedValue([]);
});

describe("useWorkflow", () => {
  it("uploads a job description and advances extraction and fit, blocking on low fit", async () => {
    uploadDocument.mockResolvedValue({ id: "doc-jd", text_preview: "preview" });
    runExtraction.mockResolvedValue({
      job_description: {},
      profile: {},
      projects: [],
      experience: [],
    });
    runFitAnalysis.mockResolvedValue({
      report: {
        overall_score: 42,
        score_band: "low_fit",
        recommendation: "upskill_first",
        resume_generation_allowed: false,
        cover_letter_generation_allowed: false,
      },
    });

    const id = freshChatId();
    const { result } = renderHook(() => useWorkflow(id));

    await act(async () => {
      await result.current.uploadFiles([new File(["jd"], "jd.md")], "job_description");
    });
    expect(result.current.hasJobDescription).toBe(true);
    expect(result.current.files[0].uploadStatus).toBe("uploaded");

    await act(async () => {
      await result.current.runExtractionStage();
    });
    expect(result.current.stages.extraction.status).toBe("success");

    await act(async () => {
      await result.current.runFitStage();
    });
    expect(result.current.stages.fit.status).toBe("success");
    expect(result.current.lowFit).toBe(true);
    expect(result.current.generationAllowed).toBe(false);
    expect(result.current.stages.resume.status).toBe("blocked");
    expect(result.current.stages.cover_letter.status).toBe("blocked");
    expect(result.current.stages.render.status).toBe("blocked");
  });

  it("surfaces backend errors and marks the file as failed", async () => {
    uploadDocument.mockRejectedValue(new Error("backend exploded"));

    const id = freshChatId();
    const { result } = renderHook(() => useWorkflow(id));

    await act(async () => {
      await result.current.uploadFiles([new File(["jd"], "jd.md")], "job_description");
    });

    expect(result.current.error).toBeTruthy();
    expect(result.current.files[0].uploadStatus).toBe("failed");
  });

  it("allows generation when fit permits it", async () => {
    uploadDocument.mockResolvedValue({ id: "doc-jd", text_preview: "" });
    runExtraction.mockResolvedValue({ job_description: {}, profile: {}, projects: [], experience: [] });
    runFitAnalysis.mockResolvedValue({
      report: {
        overall_score: 82,
        score_band: "good_fit",
        recommendation: "apply",
        resume_generation_allowed: true,
        cover_letter_generation_allowed: true,
      },
    });

    const id = freshChatId();
    const { result } = renderHook(() => useWorkflow(id));
    await act(async () => {
      await result.current.uploadFiles([new File(["jd"], "jd.md")], "job_description");
    });
    await act(async () => {
      await result.current.runExtractionStage();
    });
    await act(async () => {
      await result.current.runFitStage();
    });

    expect(result.current.generationAllowed).toBe(true);
    expect(result.current.coverLetterAllowed).toBe(true);
    expect(result.current.stages.resume.status).toBe("pending");
  });

  it("updates the chat title from the parsed job description after extraction", async () => {
    uploadDocument.mockResolvedValue({ id: "doc-jd", text_preview: "" });
    runExtraction.mockResolvedValue({
      job_description: { company_name: "Pond", job_title: "AI Engineer" },
      profile: {},
      projects: [],
      experience: [],
    });
    const id = freshChatId();
    updateChat.mockResolvedValue({
      id,
      company_name: "Pond",
      job_title: "AI Engineer",
      status: "draft",
      notes: null,
      created_at: "2026-06-10T00:00:00Z",
      updated_at: "2026-06-10T00:00:00Z",
    });

    const { result } = renderHook(() => useWorkflow(id));
    await act(async () => {
      await result.current.uploadFiles([new File(["jd"], "jd.md")], "job_description");
    });
    await act(async () => {
      await result.current.runExtractionStage();
    });

    expect(updateChat).toHaveBeenCalledWith(id, {
      company_name: "Pond",
      job_title: "AI Engineer",
    });
    expect(useChatStore.getState().chats.find((chat) => chat.id === id)?.company_name).toBe("Pond");
  });

  it("prevents double-submitting a stage", async () => {
    let resolveExtraction: ((value: unknown) => void) | undefined;
    runExtraction.mockImplementation(
      () =>
        new Promise((resolve) => {
          resolveExtraction = resolve;
        }),
    );

    const id = freshChatId();
    const { result } = renderHook(() => useWorkflow(id));

    await act(async () => {
      const first = result.current.runExtractionStage();
      const second = result.current.runExtractionStage();
      resolveExtraction?.({ job_description: {}, profile: {}, projects: [], experience: [] });
      await Promise.all([first, second]);
    });

    expect(runExtraction).toHaveBeenCalledTimes(1);
  });
});
