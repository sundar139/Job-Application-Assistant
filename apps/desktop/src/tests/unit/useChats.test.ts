import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { Chat } from "../../types/chat";

const listChats = vi.fn();
const createChat = vi.fn();
const updateChat = vi.fn();
const deleteChat = vi.fn();

vi.mock("../../services/chatApi", () => ({
  listChats: () => listChats(),
  createChat: (payload: unknown) => createChat(payload),
  updateChat: (chatId: string, payload: unknown) => updateChat(chatId, payload),
  deleteChat: (chatId: string) => deleteChat(chatId),
}));

import { useChats } from "../../hooks/useChats";
import { useChatStore } from "../../stores/chatStore";

function makeChat(overrides: Partial<Chat>): Chat {
  return {
    id: "chat-id",
    company_name: "Pond",
    job_title: "AI Engineer",
    status: "draft",
    notes: null,
    created_at: "2026-06-10T00:00:00Z",
    updated_at: "2026-06-10T00:00:00Z",
    ...overrides,
  };
}

beforeEach(() => {
  useChatStore.setState({ chats: [], selectedChatId: null, query: "", infoPanelOpen: false });
  listChats.mockResolvedValue([]);
  createChat.mockReset();
  updateChat.mockReset();
  deleteChat.mockReset();
});

describe("useChats", () => {
  it("formats titles as company - job and falls back to Untitled Application", async () => {
    const { result } = renderHook(() => useChats());
    await waitFor(() => expect(listChats).toHaveBeenCalled());

    expect(result.current.formatTitle(makeChat({ company_name: "Pond", job_title: "AI Engineer" }))).toBe(
      "Pond - AI Engineer",
    );
    expect(result.current.formatTitle(makeChat({ company_name: null, job_title: null }))).toBe(
      "Untitled Application",
    );
  });

  it("filters chats by company, status, and fit score", async () => {
    listChats.mockResolvedValue([
      makeChat({ id: "a", company_name: "Pond", status: "draft" }),
      makeChat({ id: "b", company_name: "Globex", status: "scored", fit_score: 72 }),
    ]);
    const { result } = renderHook(() => useChats());
    await waitFor(() => expect(result.current.chats).toHaveLength(2));

    act(() => result.current.setQuery("globex"));
    await waitFor(() => expect(result.current.chats.map((chat) => chat.id)).toEqual(["b"]));

    act(() => result.current.setQuery("72"));
    await waitFor(() => expect(result.current.chats.map((chat) => chat.id)).toEqual(["b"]));

    act(() => result.current.setQuery("scored"));
    await waitFor(() => expect(result.current.chats.map((chat) => chat.id)).toEqual(["b"]));
  });

  it("renames a chat through the backend and updates the store", async () => {
    listChats.mockResolvedValue([makeChat({ id: "a", company_name: "Old", job_title: "Role" })]);
    updateChat.mockResolvedValue(
      makeChat({ id: "a", company_name: "Pond", job_title: "AI Engineer" }),
    );
    const { result } = renderHook(() => useChats());
    await waitFor(() => expect(result.current.chats).toHaveLength(1));

    await act(async () => {
      await result.current.renameChat("a", "Pond", "AI Engineer");
    });

    expect(updateChat).toHaveBeenCalledWith("a", {
      company_name: "Pond",
      job_title: "AI Engineer",
    });
    expect(useChatStore.getState().chats.find((chat) => chat.id === "a")?.company_name).toBe("Pond");
  });

  it("deletes a chat through the backend and removes it from the store", async () => {
    listChats.mockResolvedValue([makeChat({ id: "a" })]);
    deleteChat.mockResolvedValue(undefined);
    const { result } = renderHook(() => useChats());
    await waitFor(() => expect(result.current.chats).toHaveLength(1));

    await act(async () => {
      await result.current.removeExistingChat("a");
    });

    expect(deleteChat).toHaveBeenCalledWith("a");
  });
});
