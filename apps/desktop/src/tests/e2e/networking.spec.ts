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
  await page.getByRole("tab", { name: "Strategy" }).click();
  await page.getByRole("button", { name: "Generate strategy" }).click();
  await page.getByRole("tab", { name: "Networking" }).click();
});

test("renders manual LinkedIn queries with the no-automation notice", async ({ page }) => {
  await expect(page.getByText(/manual search only/i)).toBeVisible();
  const query = page.getByText('site:linkedin.com/in "Pond & Company" "Recruiter" "AI Engineer"');
  await expect(query).toBeVisible();
});

test("does not call linkedin.com from the renderer", async ({ page }) => {
  const linkedinRequests: string[] = [];
  page.on("request", (request) => {
    if (request.url().includes("linkedin.com")) {
      linkedinRequests.push(request.url());
    }
  });
  await page.getByRole("button", { name: "Generate networking plan" }).click();
  await expect(page.getByText(/Day 0/)).toBeVisible();
  expect(linkedinRequests).toEqual([]);
});

test("adds a contact, updates status, and sets a follow-up", async ({ page }) => {
  await page.getByLabel("Contact company").fill("Pond & Company");
  await page.getByLabel("Contact role").fill("Recruiter");
  await page.getByRole("button", { name: "Add contact" }).click();

  const card = page.locator('[aria-label^="Contact "]').first();
  await expect(card).toBeVisible();

  await card.getByLabel(/^Status for/).selectOption("contacted");
  await card.getByLabel(/^Next follow-up for/).fill("2026-07-01");

  await expect(page.getByText(/Next contact follow-ups/)).toBeVisible();
});
