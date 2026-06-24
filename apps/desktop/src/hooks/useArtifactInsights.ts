import { useCallback, useEffect, useState } from "react";

import { getChatClaimRisks, getChatEvidenceTraces } from "../services/dashboardApi";
import { describeApiError } from "../services/apiClient";
import type { ClaimRisk, EvidenceTrace } from "../types/dashboard";

export function useArtifactInsights(chatId: string | null) {
  const [claimRisks, setClaimRisks] = useState<ClaimRisk[]>([]);
  const [evidenceTraces, setEvidenceTraces] = useState<EvidenceTrace[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const revalidate = useCallback(async () => {
    if (!chatId) {
      setClaimRisks([]);
      setEvidenceTraces([]);
      return;
    }
    setLoading(true);
    setError(null);
    const [risks, traces] = await Promise.allSettled([
      getChatClaimRisks(chatId),
      getChatEvidenceTraces(chatId),
    ]);
    setClaimRisks(
      risks.status === "fulfilled" && Array.isArray(risks.value) ? risks.value : [],
    );
    setEvidenceTraces(
      traces.status === "fulfilled" && Array.isArray(traces.value) ? traces.value : [],
    );
    if (risks.status === "rejected" && traces.status === "rejected") {
      setError(describeApiError(risks.reason));
    }
    setLoading(false);
  }, [chatId]);

  useEffect(() => {
    void revalidate();
  }, [revalidate]);

  return {
    claimRisks,
    evidenceTraces,
    resumeTraces: evidenceTraces.filter(
      (trace) => trace.artifact_type !== "cover_letter_paragraph",
    ),
    coverLetterTraces: evidenceTraces.filter(
      (trace) => trace.artifact_type === "cover_letter_paragraph",
    ),
    loading,
    error,
    revalidate,
  };
}
