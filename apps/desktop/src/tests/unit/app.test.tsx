import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import App from "../../App";

vi.mock("../../hooks/useChats", () => ({
  useChats: () => ({
    chats: [],
    query: "",
    selectedChatId: null,
    selectedChat: null,
    setQuery: vi.fn(),
    setSelectedChatId: vi.fn(),
    createNewChat: vi.fn(async () => ({})),
    renameChat: vi.fn(async () => ({})),
    updateChatFields: vi.fn(async () => ({})),
    removeExistingChat: vi.fn(async () => ({})),
    refresh: vi.fn(async () => undefined),
    formatTitle: () => "Untitled Application",
    infoSummary: {
      companyName: "-",
      jobTitle: "-",
      createdAt: "2026-06-24T00:00:00Z",
      updatedAt: "2026-06-24T00:00:00Z",
      status: "draft",
      fitScore: "-",
      generatedFiles: [],
      notes: "",
      selectedProjects: [],
    },
  }),
}));

describe("App", () => {
  it("renders the application title", () => {
    render(<App />);
    expect(
      screen.getByRole("heading", { name: "Job Application Assistant" }),
    ).toBeInTheDocument();
  });
});
