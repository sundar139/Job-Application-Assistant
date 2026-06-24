import { useCallback, useEffect, useMemo, useState } from "react";

import { createChat, deleteChat, listChats, updateChat } from "../services/chatApi";
import { useChatStore } from "../stores/chatStore";
import type { Chat, ChatCreateInput, ChatUpdateInput } from "../types/chat";

export type ChatInfoSummary = {
  companyName: string;
  jobTitle: string;
  createdAt: string;
  updatedAt: string;
  status: string;
  fitScore: string;
  generatedFiles: string[];
  notes: string;
  selectedProjects: string[];
};

function readableChatTitle(chat: Chat): string {
  const company = chat.company_name?.trim();
  const title = chat.job_title?.trim();
  if (!company || !title) {
    return "Untitled Application";
  }
  return `${company} - ${title}`;
}

function buildInfoSummary(chat: Chat | null): ChatInfoSummary {
  if (!chat) {
    const now = new Date().toISOString();
    return {
      companyName: "-",
      jobTitle: "-",
      createdAt: now,
      updatedAt: now,
      status: "draft",
      fitScore: "-",
      generatedFiles: [],
      notes: "",
      selectedProjects: [],
    };
  }

  return {
    companyName: chat.company_name?.trim() || "-",
    jobTitle: chat.job_title?.trim() || "-",
    createdAt: chat.created_at,
    updatedAt: chat.updated_at,
    status: chat.status,
    fitScore: chat.fit_score != null ? String(chat.fit_score) : "-",
    generatedFiles: [],
    notes: chat.notes ?? "",
    selectedProjects: [],
  };
}

export function useChats() {
  const { chats, query, selectedChatId, setChats, setQuery, setSelectedChatId, upsertChat, removeChat } = useChatStore();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await listChats();
      setChats(data);
      if (!selectedChatId && data.length > 0) {
        setSelectedChatId(data[0].id);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load chats.");
    } finally {
      setLoading(false);
    }
  }, [selectedChatId, setChats, setSelectedChatId]);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const createNewChat = useCallback(async (input: ChatCreateInput = {}) => {
    const payload: ChatCreateInput = {
      company_name: input.company_name ?? null,
      job_title: input.job_title ?? null,
      notes: input.notes ?? null,
    };
    const chat = await createChat(payload);
    upsertChat(chat);
    setSelectedChatId(chat.id);
    return chat;
  }, [setSelectedChatId, upsertChat]);

  const renameChat = useCallback(async (chatId: string, companyName: string, jobTitle: string) => {
    const updated = await updateChat(chatId, {
      company_name: companyName || null,
      job_title: jobTitle || null,
    });
    upsertChat(updated);
    return updated;
  }, [upsertChat]);

  const updateChatFields = useCallback(async (chatId: string, fields: ChatUpdateInput) => {
    const updated = await updateChat(chatId, fields);
    upsertChat(updated);
    return updated;
  }, [upsertChat]);

  const removeExistingChat = useCallback(async (chatId: string) => {
    await deleteChat(chatId);
    removeChat(chatId);
  }, [removeChat]);

  const filteredChats = useMemo(() => {
    const term = query.trim().toLowerCase();
    if (!term) {
      return chats;
    }

    return chats.filter((chat) => {
      const searchData = [
        chat.company_name ?? "",
        chat.job_title ?? "",
        chat.status ?? "",
        chat.notes ?? "",
        chat.fit_score != null ? String(chat.fit_score) : "",
        new Date(chat.created_at).toLocaleDateString(),
        new Date(chat.created_at).toLocaleTimeString(),
      ]
        .join(" ")
        .toLowerCase();
      return searchData.includes(term);
    });
  }, [chats, query]);

  const selectedChat = chats.find((chat) => chat.id === selectedChatId) ?? null;

  return {
    loading,
    error,
    query,
    chats: filteredChats,
    selectedChatId,
    selectedChat,
    selectedTitle: selectedChat ? readableChatTitle(selectedChat) : "Untitled Application",
    infoSummary: buildInfoSummary(selectedChat),
    setQuery,
    setSelectedChatId,
    createNewChat,
    renameChat,
    updateChatFields,
    removeExistingChat,
    refresh,
    formatTitle: readableChatTitle,
  };
}
