import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { EmailGeneratorPanel } from "../../components/strategy/EmailGeneratorPanel";
import type { EmailContent } from "../../types/strategy";

function email(overrides: Partial<EmailContent> = {}): EmailContent {
  return {
    email_type: "application_submission",
    subject: "Application: AI Engineer at Pond & Company",
    greeting: "Dear [Hiring Manager Name],",
    body: "This is the email body.",
    closing: "Best regards, [Your Name]",
    placeholders: ["[Hiring Manager Name]"],
    company_name: "Pond & Company",
    job_title: "AI Engineer",
    selected_project_names: [],
    validation_result: { is_valid: true, checks: [], warnings: [] },
    word_count: 5,
    ...overrides,
  };
}

describe("EmailGeneratorPanel", () => {
  beforeEach(() => {
    Object.assign(navigator, {
      clipboard: { writeText: vi.fn().mockResolvedValue(undefined) },
    });
  });

  it("renders all email types for an allowed fit", () => {
    render(
      <EmailGeneratorPanel
        emails={[email(), email({ email_type: "recruiter_follow_up" })]}
        blockedEmailTypes={[]}
        lowFit={false}
      />,
    );
    expect(screen.getByText(/application submission/i)).toBeInTheDocument();
    expect(screen.getByText(/recruiter follow up/i)).toBeInTheDocument();
  });

  it("shows the low-fit blocking notice and hides submission emails", () => {
    render(
      <EmailGeneratorPanel
        emails={[email({ email_type: "networking" })]}
        blockedEmailTypes={["application_submission"]}
        lowFit
      />,
    );
    expect(screen.getByText(/apply-oriented emails are blocked/i)).toBeInTheDocument();
    // No editable email card is rendered for the blocked submission email.
    expect(
      screen.queryByLabelText(/email template application submission/i),
    ).not.toBeInTheDocument();
    // It is listed under blocked email types instead.
    expect(screen.getByText(/blocked email types/i)).toBeInTheDocument();
  });

  it("copies email text via the clipboard", async () => {
    render(
      <EmailGeneratorPanel emails={[email()]} blockedEmailTypes={[]} lowFit={false} />,
    );
    fireEvent.click(screen.getByRole("button", { name: /copy email/i }));
    await waitFor(() => {
      expect(navigator.clipboard.writeText).toHaveBeenCalledTimes(1);
    });
  });
});
