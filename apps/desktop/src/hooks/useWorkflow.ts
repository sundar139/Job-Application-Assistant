import { useCallback, useEffect, useMemo, useRef } from "react";

import { derivePipeline } from "../lib/pipeline";
import { describeApiError } from "../services/apiClient";
import { createMessage, listMessages, updateChat } from "../services/chatApi";
import { generateCoverLetterForChat } from "../services/coverLetterApi";
import { uploadDocument } from "../services/documentApi";
import { runExtraction } from "../services/extractionApi";
import { runFitAnalysis } from "../services/fitApi";
import { renderApplication } from "../services/renderingApi";
import { generateResumeForChat } from "../services/resumeApi";
import { useChatStore } from "../stores/chatStore";
import { useWorkflowStore } from "../stores/workflowStore";
import type { DocumentKind, PipelineStageId, UploadedFile } from "../types/workflow";

function readJobDescriptionIdentity(
  jobDescription: unknown,
): { company_name: string | null; job_title: string | null } | null {
  if (!jobDescription || typeof jobDescription !== "object") {
    return null;
  }
  const record = jobDescription as Record<string, unknown>;
  const company = typeof record.company_name === "string" ? record.company_name : null;
  const title = typeof record.job_title === "string" ? record.job_title : null;
  if (!company && !title) {
    return null;
  }
  return { company_name: company, job_title: title };
}

let localIdCounter = 0;
function nextLocalId(): string {
  localIdCounter += 1;
  return `file-${Date.now()}-${localIdCounter}`;
}

function documentIdForKind(files: UploadedFile[], kind: DocumentKind): string | undefined {
  const match = [...files].reverse().find((file) => file.kind === kind && file.documentId);
  return match?.documentId ?? undefined;
}

export function useWorkflow(chatId: string | null) {
  const {
    files,
    messages,
    stages,
    extraction,
    fitReport,
    error,
    loadForChat,
    setMessages,
    addMessage,
    addFile,
    updateFile,
    removeFile,
    setStage,
    setExtraction,
    setFitReport,
    setError,
  } = useWorkflowStore();

  useEffect(() => {
    loadForChat(chatId);
    if (!chatId) {
      return;
    }
    let cancelled = false;
    void (async () => {
      try {
        const history = await listMessages(chatId);
        if (!cancelled) {
          setMessages(history);
        }
      } catch {
        // Message history is non-critical; the composer still works without it.
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [chatId, loadForChat, setMessages]);

  const uploadFiles = useCallback(
    async (fileList: File[], kind: DocumentKind) => {
      if (!chatId) {
        return;
      }
      setError(null);
      for (const file of fileList) {
        const localId = nextLocalId();
        addFile({
          localId,
          documentId: null,
          filename: file.name,
          kind,
          uploadStatus: "uploading",
          extractionStatus: "pending",
          textPreview: "",
          error: null,
        });
        try {
          const metadata = await uploadDocument(chatId, file, kind);
          updateFile(localId, {
            documentId: metadata.id,
            uploadStatus: "uploaded",
            textPreview: metadata.text_preview ?? "",
          });
        } catch (err) {
          const message = describeApiError(err);
          updateFile(localId, { uploadStatus: "failed", error: message });
          setError(message);
        }
      }
    },
    [addFile, chatId, setError, updateFile],
  );

  const saveTextAsJobDescription = useCallback(
    async (text: string, filename = "job-description.txt") => {
      const trimmed = text.trim();
      if (!trimmed) {
        return;
      }
      const file = new File([trimmed], filename, { type: "text/plain" });
      await uploadFiles([file], "job_description");
    },
    [uploadFiles],
  );

  const sendMessage = useCallback(
    async (content: string) => {
      const trimmed = content.trim();
      if (!chatId || !trimmed) {
        return;
      }
      try {
        const message = await createMessage(chatId, { role: "user", content: trimmed });
        addMessage(message);
      } catch (err) {
        setError(describeApiError(err));
      }
    },
    [addMessage, chatId, setError],
  );

  const inFlight = useRef<Set<PipelineStageId>>(new Set());

  const runStage = useCallback(
    async (id: PipelineStageId, action: () => Promise<void>) => {
      // Synchronous ref guard prevents double-submit even before the "running"
      // status has been committed to state.
      if (!chatId || stages[id].status === "running" || inFlight.current.has(id)) {
        return;
      }
      inFlight.current.add(id);
      setError(null);
      setStage(id, "running");
      try {
        await action();
      } catch (err) {
        const message = describeApiError(err);
        setStage(id, "failed", message);
        setError(message);
      } finally {
        inFlight.current.delete(id);
      }
    },
    [chatId, setError, setStage, stages],
  );

  const runExtractionStage = useCallback(
    () =>
      runStage("extraction", async () => {
        const result = await runExtraction(chatId as string, {
          job_description_document_id: documentIdForKind(files, "job_description"),
          resume_document_id: documentIdForKind(files, "resume"),
          projects_document_id: documentIdForKind(files, "projects"),
          experience_document_id: documentIdForKind(files, "experience"),
        });
        setExtraction(result);
        files.forEach((file) => {
          if (file.documentId) {
            updateFile(file.localId, { extractionStatus: "success" });
          }
        });
        setStage("extraction", "success");

        // Update the chat title to "Company – Job Title" once the JD is parsed.
        const identity = readJobDescriptionIdentity(result.job_description);
        if (identity) {
          try {
            const updatedChat = await updateChat(chatId as string, identity);
            useChatStore.getState().upsertChat(updatedChat);
          } catch {
            // Title sync is best-effort; the extraction result still stands.
          }
        }
      }),
    [chatId, files, runStage, setExtraction, setStage, updateFile],
  );

  const runFitStage = useCallback(
    () =>
      runStage("fit", async () => {
        if (!extraction) {
          throw new Error("Run extraction before fit analysis.");
        }
        const { report } = await runFitAnalysis(chatId as string, {
          job_description: extraction.job_description,
          profile: extraction.profile,
          projects: extraction.projects,
          experience: extraction.experience,
        });
        setFitReport(report);
        setStage("fit", "success");
        if (!report.resume_generation_allowed) {
          setStage("resume", "blocked", "Fit score is too low to generate a résumé.");
        }
        if (!report.cover_letter_generation_allowed) {
          setStage("cover_letter", "blocked", "Fit score is too low to generate a cover letter.");
        }
        if (!report.resume_generation_allowed) {
          setStage("render", "blocked", "Generation is blocked, so there is nothing to render.");
        }
      }),
    [chatId, extraction, runStage, setFitReport, setStage],
  );

  const generateResumeStage = useCallback(
    () =>
      runStage("resume", async () => {
        if (!fitReport?.resume_generation_allowed) {
          throw new Error("Résumé generation is blocked by the current fit score.");
        }
        await generateResumeForChat(chatId as string);
        setStage("resume", "success");
      }),
    [chatId, fitReport, runStage, setStage],
  );

  const generateCoverLetterStage = useCallback(
    () =>
      runStage("cover_letter", async () => {
        if (!fitReport?.cover_letter_generation_allowed) {
          throw new Error("Cover letter generation is blocked by the current fit score.");
        }
        await generateCoverLetterForChat(chatId as string);
        setStage("cover_letter", "success");
      }),
    [chatId, fitReport, runStage, setStage],
  );

  const renderStage = useCallback(
    () =>
      runStage("render", async () => {
        if (!fitReport?.resume_generation_allowed) {
          throw new Error("Rendering is blocked by the current fit score.");
        }
        await renderApplication(chatId as string);
        setStage("render", "success");
      }),
    [chatId, fitReport, runStage, setStage],
  );

  const hasJobDescription = useMemo(
    () => files.some((file) => file.kind === "job_description" && file.documentId),
    [files],
  );

  const uploading = useMemo(() => files.some((file) => file.uploadStatus === "uploading"), [files]);

  const generationAllowed = fitReport?.resume_generation_allowed ?? false;
  const coverLetterAllowed = fitReport?.cover_letter_generation_allowed ?? false;
  const lowFit = fitReport ? fitReport.overall_score < 60 : false;

  const pipeline = useMemo(
    () =>
      derivePipeline({
        hasJobDescription,
        hasExtraction: extraction !== null,
        fitReport,
        stages,
      }),
    [extraction, fitReport, hasJobDescription, stages],
  );

  return {
    files,
    messages,
    stages,
    extraction,
    fitReport,
    error,
    hasJobDescription,
    uploading,
    generationAllowed,
    coverLetterAllowed,
    lowFit,
    pipeline,
    uploadFiles,
    saveTextAsJobDescription,
    sendMessage,
    removeFile,
    setError,
    runExtractionStage,
    runFitStage,
    generateResumeStage,
    generateCoverLetterStage,
    renderStage,
  };
}
