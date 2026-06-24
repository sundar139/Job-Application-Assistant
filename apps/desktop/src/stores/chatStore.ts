import { create } from "zustand";

import type { Chat } from "../types/chat";

type ChatStoreState = {
  chats: Chat[];
  selectedChatId: string | null;
  query: string;
  infoPanelOpen: boolean;
  setChats: (chats: Chat[]) => void;
  setSelectedChatId: (chatId: string | null) => void;
  setQuery: (query: string) => void;
  setInfoPanelOpen: (open: boolean) => void;
  upsertChat: (chat: Chat) => void;
  removeChat: (chatId: string) => void;
};

function sortChats(chats: Chat[]): Chat[] {
  return [...chats].sort((a, b) => {
    const dateA = new Date(a.updated_at).getTime();
    const dateB = new Date(b.updated_at).getTime();
    return dateB - dateA;
  });
}

export const useChatStore = create<ChatStoreState>((set) => ({
  chats: [],
  selectedChatId: null,
  query: "",
  infoPanelOpen: false,
  setChats: (chats) =>
    set(() => ({
      chats: sortChats(chats),
    })),
  setSelectedChatId: (chatId) => set(() => ({ selectedChatId: chatId })),
  setQuery: (query) => set(() => ({ query })),
  setInfoPanelOpen: (open) => set(() => ({ infoPanelOpen: open })),
  upsertChat: (chat) =>
    set((state) => {
      const existing = state.chats.filter((item) => item.id !== chat.id);
      return { chats: sortChats([chat, ...existing]) };
    }),
  removeChat: (chatId) =>
    set((state) => ({
      chats: state.chats.filter((chat) => chat.id !== chatId),
      selectedChatId: state.selectedChatId === chatId ? null : state.selectedChatId,
    })),
}));
