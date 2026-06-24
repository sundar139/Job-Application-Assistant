import { create } from "zustand";

import type { EmailContent, StrategyPackage } from "../types/strategy";

type StrategyStoreState = {
  chatId: string | null;
  strategyPackage: StrategyPackage | null;
  emails: EmailContent[];
  blockedEmailTypes: string[];
  loading: boolean;
  error: string | null;
  loadForChat: (chatId: string | null) => void;
  setStrategyPackage: (pkg: StrategyPackage | null) => void;
  setEmails: (emails: EmailContent[]) => void;
  setBlockedEmailTypes: (types: string[]) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
};

export const useStrategyStore = create<StrategyStoreState>((set) => ({
  chatId: null,
  strategyPackage: null,
  emails: [],
  blockedEmailTypes: [],
  loading: false,
  error: null,
  loadForChat: (chatId) =>
    set((state) => {
      if (state.chatId === chatId) {
        return state;
      }
      return {
        chatId,
        strategyPackage: null,
        emails: [],
        blockedEmailTypes: [],
        loading: false,
        error: null,
      };
    }),
  setStrategyPackage: (pkg) =>
    set(() => ({
      strategyPackage: pkg,
      emails: pkg?.emails ?? [],
    })),
  setEmails: (emails) => set(() => ({ emails })),
  setBlockedEmailTypes: (types) => set(() => ({ blockedEmailTypes: types })),
  setLoading: (loading) => set(() => ({ loading })),
  setError: (error) => set(() => ({ error })),
}));
