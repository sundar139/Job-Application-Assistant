import { describe, expect, it } from "vitest";

import type { Chat } from "../../types/chat";
import { useChatStore } from "../../stores/chatStore";

function chat(id: string, updatedAt: string): Chat {
  return {
    id,
    company_name: "Pond",
    job_title: "AI Engineer",
    status: "draft",
    notes: null,
    created_at: updatedAt,
    updated_at: updatedAt,
  };
}

describe("chatStore", () => {
  it("sorts chats by newest first", () => {
    useChatStore.getState().setChats([chat("old", "2026-06-01T00:00:00Z"), chat("new", "2026-06-10T00:00:00Z")]);
    const chats = useChatStore.getState().chats;
    expect(chats[0]?.id).toBe("new");
  });

  it("removes selected chat cleanly", () => {
    useChatStore.getState().setChats([chat("a", "2026-06-10T00:00:00Z")]);
    useChatStore.getState().setSelectedChatId("a");
    useChatStore.getState().removeChat("a");
    expect(useChatStore.getState().selectedChatId).toBeNull();
  });
});
