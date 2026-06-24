import { create } from "zustand";

import type { Message } from "../types/chat";
import type {
  FitReport,
  PipelineStageId,
  StageState,
  StructuredExtraction,
  UploadedFile,
  WorkflowStatus,
} from "../types/workflow";

const STAGE_IDS: PipelineStageId[] = ["extraction", "fit", "resume", "cover_letter", "render"];

function initialStages(): Record<PipelineStageId, StageState> {
  return STAGE_IDS.reduce(
    (acc, id) => {
      acc[id] = { status: "pending", message: null };
      return acc;
    },
    {} as Record<PipelineStageId, StageState>,
  );
}

type WorkflowStoreState = {
  chatId: string | null;
  files: UploadedFile[];
  messages: Message[];
  stages: Record<PipelineStageId, StageState>;
  extraction: StructuredExtraction | null;
  fitReport: FitReport | null;
  error: string | null;
  loadForChat: (chatId: string | null) => void;
  setMessages: (messages: Message[]) => void;
  addMessage: (message: Message) => void;
  addFile: (file: UploadedFile) => void;
  updateFile: (localId: string, changes: Partial<UploadedFile>) => void;
  removeFile: (localId: string) => void;
  setStage: (id: PipelineStageId, status: WorkflowStatus, message?: string | null) => void;
  setExtraction: (extraction: StructuredExtraction | null) => void;
  setFitReport: (report: FitReport | null) => void;
  setError: (error: string | null) => void;
  reset: () => void;
};

export const useWorkflowStore = create<WorkflowStoreState>((set) => ({
  chatId: null,
  files: [],
  messages: [],
  stages: initialStages(),
  extraction: null,
  fitReport: null,
  error: null,
  loadForChat: (chatId) =>
    set((state) => {
      if (state.chatId === chatId) {
        return state;
      }
      return {
        chatId,
        files: [],
        messages: [],
        stages: initialStages(),
        extraction: null,
        fitReport: null,
        error: null,
      };
    }),
  setMessages: (messages) => set(() => ({ messages })),
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  addFile: (file) => set((state) => ({ files: [...state.files, file] })),
  updateFile: (localId, changes) =>
    set((state) => ({
      files: state.files.map((file) =>
        file.localId === localId ? { ...file, ...changes } : file,
      ),
    })),
  removeFile: (localId) =>
    set((state) => ({ files: state.files.filter((file) => file.localId !== localId) })),
  setStage: (id, status, message = null) =>
    set((state) => ({
      stages: { ...state.stages, [id]: { status, message } },
    })),
  setExtraction: (extraction) => set(() => ({ extraction })),
  setFitReport: (report) => set(() => ({ fitReport: report })),
  setError: (error) => set(() => ({ error })),
  reset: () =>
    set(() => ({
      files: [],
      messages: [],
      stages: initialStages(),
      extraction: null,
      fitReport: null,
      error: null,
    })),
}));
