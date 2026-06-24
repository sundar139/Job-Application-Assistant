import { expect, test } from "@playwright/test";

import { installBackendMock } from "./mockBackend";

const now = "2026-06-10T00:00:00Z";

const chats = [
  {
    id: "chat-pond",
    company_name: "Pond",
    job_title: "AI Engineer",
    status: "draft",
    notes: "distributed systems",
    created_at: now,
    updated_at: now,
    fit_score: 82,
  },
  {
    id: "chat-globex",
    company_name: "Globex",
    job_title: "Data Scientist",
    status: "scored",
    notes: "nlp",
    created_at: "2026-06-01T00:00:00Z",
    updated_at: "2026-06-01T00:00:00Z",
    fit_score: 55,
  },
];

test.beforeEach(async ({ page }) => {
  await installBackendMock(page, { chats });
  await page.goto("/");
});

test("renders existing chats as Company - Job Title", async ({ page }) => {
  await expect(page.getByRole("button", { name: /Pond - AI Engineer/ })).toBeVisible();
  await expect(page.getByRole("button", { name: /Globex - Data Scientist/ })).toBeVisible();
});

test("creates a new chat from the sidebar", async ({ page }) => {
  await page.getByRole("button", { name: "New Chat" }).click();
  await expect(page.getByRole("button", { name: /Untitled Application/ })).toBeVisible();
});

test("shows a context menu with Rename, Delete, Share and Info", async ({ page }) => {
  await page.getByRole("button", { name: /Pond - AI Engineer/ }).click({ button: "right" });
  const menu = page.getByRole("menu", { name: "Chat actions" });
  await expect(menu).toBeVisible();
  for (const action of ["Rename", "Delete", "Share", "Info"]) {
    await expect(menu.getByRole("button", { name: action })).toBeVisible();
  }
});

test("filters chats by search query", async ({ page }) => {
  await page.getByRole("textbox", { name: "Search chats" }).fill("globex");
  await expect(page.getByRole("button", { name: /Globex - Data Scientist/ })).toBeVisible();
  await expect(page.getByRole("button", { name: /Pond - AI Engineer/ })).toHaveCount(0);
});
