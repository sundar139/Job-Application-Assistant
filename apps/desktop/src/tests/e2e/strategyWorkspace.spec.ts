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

test.describe("strategy workspace (allowed fit)", () => {
  test.beforeEach(async ({ page }) => {
    await installBackendMock(page, { chats: [chat], fitAllowed: true });
    await page.goto("/");
    await page.getByRole("tab", { name: "Strategy" }).click();
    await page.getByRole("button", { name: "Generate strategy" }).click();
  });

  test("shows the application recommendation", async ({ page }) => {
    await expect(page.getByLabel("Application recommendation")).toContainText(/apply/i);
    await expect(page.getByText(/Pond & Company/).first()).toBeVisible();
  });

  test("generates all allowed emails with valid subject and body", async ({ page }) => {
    await page.getByRole("tab", { name: "Emails" }).click();
    const cards = page.locator('[aria-label^="Email template "]');
    await expect(cards).toHaveCount(8);

    // Every subject is within 50 characters and bodies are 100-300 words.
    const subjects = await page.getByText(/chars\)/).allTextContents();
    for (const subjectLine of subjects) {
      const match = subjectLine.match(/\((\d+) chars\)/);
      expect(match).not.toBeNull();
      expect(Number(match?.[1])).toBeLessThanOrEqual(50);
    }
    const wordCounts = await page.getByText(/\d+ words/).allTextContents();
    for (const line of wordCounts) {
      const count = Number(line.match(/(\d+) words/)?.[1]);
      expect(count).toBeGreaterThanOrEqual(100);
      expect(count).toBeLessThanOrEqual(300);
    }
  });

  test("shows interview prep questions including selected projects", async ({ page }) => {
    await page.getByRole("tab", { name: "Interview prep" }).click();
    await expect(page.getByText(/Walk me through Claims Triage Copilot/)).toBeVisible();
  });
});

test.describe("strategy workspace (low fit)", () => {
  test.beforeEach(async ({ page }) => {
    await installBackendMock(page, { chats: [chat], fitAllowed: false });
    await page.goto("/");
    await page.getByRole("tab", { name: "Strategy" }).click();
    await page.getByRole("button", { name: "Generate strategy" }).click();
  });

  test("blocks apply-oriented emails and shows the gap-closing notice", async ({ page }) => {
    await expect(page.getByLabel("Application recommendation")).toContainText(
      /do not apply/i,
    );
    await page.getByRole("tab", { name: "Emails" }).click();
    await expect(page.getByText(/apply-oriented emails are blocked/i)).toBeVisible();
    await expect(
      page.locator('[aria-label="Email template application submission"]'),
    ).toHaveCount(0);
  });
});
