import { create } from "zustand";

import type { CoverLetterContent, RenderingArtifact, ResumeContent } from "../types/artifacts";

type ArtifactStoreState = {
  chatId: string | null;
  resumeContent: ResumeContent | null;
  coverLetterContent: CoverLetterContent | null;
  renderingArtifacts: RenderingArtifact[];
  loading: boolean;
  error: string | null;
  loadForChat: (chatId: string | null) => void;
  setResumeContent: (content: ResumeContent | null) => void;
  setCoverLetterContent: (content: CoverLetterContent | null) => void;
  setRenderingArtifacts: (artifacts: RenderingArtifact[]) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
};

export const useArtifactStore = create<ArtifactStoreState>((set) => ({
  chatId: null,
  resumeContent: null,
  coverLetterContent: null,
  renderingArtifacts: [],
  loading: false,
  error: null,
  loadForChat: (chatId) =>
    set((state) => {
      if (state.chatId === chatId) {
        return state;
      }
      return {
        chatId,
        resumeContent: null,
        coverLetterContent: null,
        renderingArtifacts: [],
        loading: false,
        error: null,
      };
    }),
  setResumeContent: (content) => set(() => ({ resumeContent: content })),
  setCoverLetterContent: (content) => set(() => ({ coverLetterContent: content })),
  setRenderingArtifacts: (artifacts) => set(() => ({ renderingArtifacts: artifacts })),
  setLoading: (loading) => set(() => ({ loading })),
  setError: (error) => set(() => ({ error })),
}));
