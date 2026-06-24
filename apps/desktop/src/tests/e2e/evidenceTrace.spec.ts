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
    fitAllowed: true,
    resumeContent: { summary: "Generated résumé", projects: [] },
  });
  await page.goto("/");
});

test("shows evidence traces with file name and section in the résumé editor", async ({
  page,
}) => {
  await page.getByRole("tab", { name: "Résumé" }).click();
  await page.getByRole("button", { name: /show evidence traces/i }).click();
  const panel = page.getByLabel("Evidence trace panel");
  await expect(panel.getByText("Projects.md")).toBeVisible();
  await expect(panel.getByText(/source_descriptions/)).toBeVisible();
});

test("shows claim risk with recommended fix in the validation tab", async ({ page }) => {
  await page.getByRole("tab", { name: "Validation" }).click();
  const claims = page.getByLabel("Claim risks");
  await expect(
    claims.getByText("Reduced inference latency by 47% across production services."),
  ).toBeVisible();
  await expect(claims.getByText(/Remove the unsupported metric/)).toBeVisible();
  await expect(page.locator('[data-risk-level="high"]')).toBeVisible();
});
