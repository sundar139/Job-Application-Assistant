import { expect, test } from "@playwright/test";

import { installBackendMock } from "./mockBackend";

test.beforeEach(async ({ page }) => {
  await installBackendMock(page, { chats: [], fitAllowed: true, pdfAvailable: true });
  await page.goto("/");
});

test("runs the full mocked workflow from new chat to artifact preview", async ({ page }) => {
  // Create and select a new chat.
  await page.getByRole("button", { name: "New Chat" }).click();
  await expect(page.getByRole("button", { name: /Untitled Application/ })).toBeVisible();

  // Upload a job description.
  await page.getByLabel("Upload supporting files").setInputFiles({
    name: "jd.md",
    mimeType: "text/markdown",
    buffer: Buffer.from("Senior AI Engineer at Pond"),
  });
  await expect(page.getByText("jd.md")).toBeVisible();

  // Extraction sets the chat title.
  await page.getByRole("button", { name: "Run extraction" }).click();
  await expect(page.getByTestId("stage-status-extraction")).toHaveText("Done");
  await expect(page.getByRole("heading", { name: /Pond .* AI Engineer/ })).toBeVisible();

  // Fit analysis permits generation.
  await page.getByRole("button", { name: "Run fit analysis" }).click();
  await expect(page.getByTestId("stage-status-fit")).toHaveText("Done");
  await expect(page.getByText(/Fit score: 82/)).toBeVisible();

  // Generation and rendering.
  await page.getByRole("button", { name: "Generate résumé" }).click();
  await expect(page.getByTestId("stage-status-resume")).toHaveText("Done");
  await page.getByRole("button", { name: "Generate cover letter" }).click();
  await expect(page.getByTestId("stage-status-cover_letter")).toHaveText("Done");
  await page.getByRole("button", { name: "Render documents" }).click();
  await expect(page.getByTestId("stage-status-render")).toHaveText("Done");

  // The rendered PDF is previewable.
  await page.getByRole("tab", { name: "Documents" }).click();
  await expect(page.getByLabel("resume PDF preview")).toBeVisible();
});

test("blocks generation actions on a low fit score", async ({ page }) => {
  await page.unroute(/\/api\/.*/);
  await installBackendMock(page, { chats: [], fitAllowed: false, overallScore: 42 });

  await page.getByRole("button", { name: "New Chat" }).click();
  await page.getByLabel("Upload supporting files").setInputFiles({
    name: "jd.md",
    mimeType: "text/markdown",
    buffer: Buffer.from("Senior AI Engineer at Pond"),
  });
  await expect(page.getByText("jd.md")).toBeVisible();

  await page.getByRole("button", { name: "Run extraction" }).click();
  await expect(page.getByTestId("stage-status-extraction")).toHaveText("Done");
  await page.getByRole("button", { name: "Run fit analysis" }).click();
  await expect(page.getByTestId("stage-status-resume")).toHaveText("Blocked");
  await expect(page.getByRole("button", { name: "Generate résumé" })).toBeDisabled();
});
