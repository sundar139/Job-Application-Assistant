import { expect, test } from "@playwright/test";

import { installBackendMock } from "./mockBackend";

test.beforeEach(async ({ page }) => {
  await installBackendMock(page, { chats: [] });
  await page.goto("/");
});

test("persists a settings change across a reload", async ({ page }) => {
  await page.getByRole("button", { name: "Settings" }).click();
  const dialog = page.getByRole("dialog", { name: "Settings" });
  await expect(dialog).toBeVisible();

  const onePage = dialog.getByRole("checkbox", { name: "Enforce one page" });
  await expect(onePage).toBeChecked();
  await onePage.uncheck();
  await expect(dialog.getByRole("status")).toContainText(/saved/i);

  await page.reload();
  await page.getByRole("button", { name: "Settings" }).click();
  const reopened = page.getByRole("dialog", { name: "Settings" });
  await expect(reopened.getByRole("checkbox", { name: "Enforce one page" })).not.toBeChecked();
});

test("shows backend default model values", async ({ page }) => {
  await page.getByRole("button", { name: "Settings" }).click();
  const dialog = page.getByRole("dialog", { name: "Settings" });
  await expect(dialog.locator('label:has-text("Fit scorer model") input')).toHaveValue("deepseek-r1:8b");
  await expect(dialog.locator('label:has-text("Embedding model") input')).toHaveValue("nomic-embed-text");
});
