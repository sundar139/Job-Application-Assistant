import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { Sidebar } from "../../components/layout/Sidebar";

vi.mock("../../hooks/useChats", () => ({
  useChats: () => ({
    chats: [
      {
        id: "chat-1",
        company_name: "Pond",
        job_title: "AI Engineer",
        status: "draft",
        notes: "note",
        created_at: "2026-06-10T00:00:00Z",
        updated_at: "2026-06-10T00:00:00Z",
      },
    ],
    query: "",
    selectedChatId: "chat-1",
    setQuery: vi.fn(),
    setSelectedChatId: vi.fn(),
    createNewChat: vi.fn(async () => ({})),
    renameChat: vi.fn(async () => ({})),
    updateChatFields: vi.fn(async () => ({})),
    removeExistingChat: vi.fn(async () => ({})),
    formatTitle: () => "Pond - AI Engineer",
  }),
}));

beforeEach(() => {
  vi.restoreAllMocks();
  Object.assign(navigator, {
    clipboard: {
      writeText: vi.fn(async () => undefined),
    },
  });
});

describe("Sidebar", () => {
  it("shows context menu actions", async () => {
    render(<Sidebar />);
    const item = screen.getByRole("button", { name: /Pond - AI Engineer/i });
    fireEvent.contextMenu(item);

    expect(screen.getByRole("menu", { name: "Chat actions" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Rename" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Delete" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Share" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Info" })).toBeInTheDocument();
  });
});
