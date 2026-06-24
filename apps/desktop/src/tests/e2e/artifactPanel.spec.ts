import { expect, test } from "@playwright/test";

import { installBackendMock } from "./mockBackend";

const now = "2026-06-10T00:00:00Z";

const chat = {
  id: "chat-pond",
  company_name: "Pond",
  job_title: "AI Engineer",
  status: "draft",
  notes: null,
  created_at: now,
  updated_at: now,
};

test.beforeEach(async ({ page }) => {
  await installBackendMock(page, {
    chats: [chat],
    pdfAvailable: false,
    resumeContent: { summary: "Original summary", bullets: ["First bullet"] },
  });
  await page.goto("/");
});

test("displays generated résumé JSON and tracks edits", async ({ page }) => {
  await page.getByRole("tab", { name: "Résumé" }).click();
  const editor = page.getByLabel("resume_content editor");
  await expect(editor).toContainText("Original summary");

  await editor.fill('{"summary":"Edited summary","bullets":["First bullet"]}');
  await expect(page.getByTestId("json-dirty")).toBeVisible();
  await expect(page.getByRole("button", { name: "Save" })).toBeEnabled();
});

test("blocks saving invalid JSON", async ({ page }) => {
  await page.getByRole("tab", { name: "Résumé" }).click();
  const editor = page.getByLabel("resume_content editor");
  await editor.fill("{ not valid json");
  await expect(page.getByRole("alert")).toContainText(/Invalid JSON/);
  await expect(page.getByRole("button", { name: "Save" })).toBeDisabled();
});

test("shows a clean unavailable state when no PDF exists", async ({ page }) => {
  await page.getByRole("tab", { name: "Documents" }).click();
  await expect(page.getByText("PDF preview unavailable.")).toBeVisible();
});
