import { useCallback, useEffect, useMemo } from "react";

import { describeApiError } from "../services/apiClient";
import { getLatestCoverLetter } from "../services/coverLetterApi";
import { listArtifacts } from "../services/renderingApi";
import { getLatestResume } from "../services/resumeApi";
import { useArtifactStore } from "../stores/artifactStore";
import type { CoverLetterContent, ResumeContent, ValidationWarning } from "../types/artifacts";

export function useArtifacts(chatId: string | null) {
  const {
    resumeContent,
    coverLetterContent,
    renderingArtifacts,
    loading,
    error,
    loadForChat,
    setResumeContent,
    setCoverLetterContent,
    setRenderingArtifacts,
    setLoading,
    setError,
  } = useArtifactStore();

  const refresh = useCallback(async () => {
    if (!chatId) {
      return;
    }
    setLoading(true);
    setError(null);
    const [resume, coverLetter, artifacts] = await Promise.allSettled([
      getLatestResume(chatId),
      getLatestCoverLetter(chatId),
      listArtifacts(chatId),
    ]);
    setResumeContent(resume.status === "fulfilled" ? resume.value : null);
    setCoverLetterContent(coverLetter.status === "fulfilled" ? coverLetter.value : null);
    setRenderingArtifacts(artifacts.status === "fulfilled" ? artifacts.value : []);
    if (artifacts.status === "rejected") {
      setError(describeApiError(artifacts.reason));
    }
    setLoading(false);
  }, [chatId, setCoverLetterContent, setError, setLoading, setRenderingArtifacts, setResumeContent]);

  useEffect(() => {
    loadForChat(chatId);
    void refresh();
  }, [chatId, loadForChat, refresh]);

  const saveResume = useCallback(
    (content: ResumeContent) => {
      setResumeContent(content);
    },
    [setResumeContent],
  );

  const saveCoverLetter = useCallback(
    (content: CoverLetterContent) => {
      setCoverLetterContent(content);
    },
    [setCoverLetterContent],
  );

  const validationWarnings = useMemo<ValidationWarning[]>(() => {
    const warnings: ValidationWarning[] = [];
    for (const result of renderingArtifacts) {
      for (const warning of result.artifact.warnings ?? []) {
        warnings.push({
          check_id: warning.code,
          status: "warning",
          risk_level: "medium",
          message: warning.message,
        });
      }
      for (const err of result.artifact.errors ?? []) {
        warnings.push({
          check_id: err.code,
          status: "error",
          risk_level: "high",
          message: err.message,
        });
      }
    }
    return warnings;
  }, [renderingArtifacts]);

  const latestPdfArtifact = useMemo(
    () => renderingArtifacts.find((result) => result.artifact.pdf_path && result.artifact.compile_success) ?? null,
    [renderingArtifacts],
  );

  // The most recent résumé render (regardless of PDF success) so the preview can
  // show either the PDF or a clean "compiler missing" explanation.
  const latestArtifact = useMemo(
    () =>
      renderingArtifacts.find((result) => result.artifact.artifact_type === "resume") ??
      renderingArtifacts[0] ??
      null,
    [renderingArtifacts],
  );

  return {
    resumeContent,
    coverLetterContent,
    renderingArtifacts,
    validationWarnings,
    latestPdfArtifact,
    latestArtifact,
    loading,
    error,
    refresh,
    saveResume,
    saveCoverLetter,
  };
}
