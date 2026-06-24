import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { LinkedinQueryList } from "../../components/strategy/LinkedinQueryList";
import type { LinkedinQuery } from "../../types/networking";

const QUERIES: LinkedinQuery[] = [
  {
    query: 'site:linkedin.com/in "Pond & Company" "Recruiter" "AI Engineer"',
    category: "recruiter",
    rationale: "Find recruiters.",
  },
  {
    query: 'site:linkedin.com/in "Pond & Company" "Talent Acquisition"',
    category: "talent_acquisition",
    rationale: "Find TA partners.",
  },
];

describe("LinkedinQueryList", () => {
  beforeEach(() => {
    Object.assign(navigator, {
      clipboard: { writeText: vi.fn().mockResolvedValue(undefined) },
    });
  });

  it("renders plain query strings", () => {
    render(<LinkedinQueryList queries={QUERIES} />);
    expect(
      screen.getByText('site:linkedin.com/in "Pond & Company" "Recruiter" "AI Engineer"'),
    ).toBeInTheDocument();
  });

  it("shows the manual-search-only notice", () => {
    render(<LinkedinQueryList queries={QUERIES} />);
    expect(screen.getByText(/manual search only/i)).toBeInTheDocument();
    expect(screen.getByText(/never\s+scrapes/i)).toBeInTheDocument();
  });

  it("copies a query through the clipboard", async () => {
    render(<LinkedinQueryList queries={QUERIES} />);
    fireEvent.click(screen.getAllByRole("button", { name: /copy/i })[0]);
    await waitFor(() => {
      expect(navigator.clipboard.writeText).toHaveBeenCalledWith(QUERIES[0].query);
    });
  });
});
