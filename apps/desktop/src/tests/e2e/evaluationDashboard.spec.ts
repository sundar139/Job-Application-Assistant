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
  await installBackendMock(page, { chats: [chat], fitAllowed: true });
  await page.goto("/");
  await page.getByRole("tab", { name: "Dashboard" }).click();
});

test("renders all 15 metric cards", async ({ page }) => {
  const grid = page.getByLabel("Quality metrics");
  const cards = grid.locator('[aria-label^="Metric "]');
  await expect(cards).toHaveCount(15);
});

test("shows Not enough data for a metric without data", async ({ page }) => {
  const card = page.locator('[aria-label="Metric Fit score consistency"]');
  await expect(card.getByText("Not enough data")).toBeVisible();
});

test("renders a high-risk claim with a recommended fix", async ({ page }) => {
  const panel = page.getByLabel("Claim risk dashboard");
  await expect(
    panel.getByText("Reduced inference latency by 47% across production services."),
  ).toBeVisible();
  await expect(panel.getByText(/Remove the unsupported metric/)).toBeVisible();
});

test("renders parsed regression log entries", async ({ page }) => {
  const panel = page.getByLabel("Regression log");
  await expect(panel.getByText("A documented regression")).toBeVisible();
  await expect(panel.getByText(/Review after refactors\./)).toBeVisible();
});

test("applies a company filter", async ({ page }) => {
  let filteredRequest = false;
  page.on("request", (request) => {
    if (request.url().includes("/api/dashboard/summary") && request.url().includes("company=")) {
      filteredRequest = true;
    }
  });
  await page.getByLabel("Filter company").fill("Pond & Company");
  await expect.poll(() => filteredRequest).toBe(true);
});
