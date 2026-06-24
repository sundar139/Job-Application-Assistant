import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { ContactTracker } from "../../components/strategy/ContactTracker";
import type { Contact } from "../../types/networking";

function contact(overrides: Partial<Contact> = {}): Contact {
  return {
    id: "contact-1",
    chat_id: "chat-1",
    name: "Jordan",
    company: "Pond & Company",
    role_or_title: "Recruiter",
    source: "manual_search",
    priority: "medium",
    status: "to_find",
    search_query_used: null,
    linkedin_url: null,
    email: null,
    notes: null,
    last_contacted_at: null,
    next_follow_up_at: null,
    created_at: null,
    updated_at: null,
    ...overrides,
  };
}

describe("ContactTracker", () => {
  it("adds a contact through the form", () => {
    const onAdd = vi.fn();
    render(
      <ContactTracker contacts={[]} onAdd={onAdd} onUpdate={vi.fn()} onDelete={vi.fn()} />,
    );
    fireEvent.change(screen.getByLabelText("Contact company"), {
      target: { value: "Pond & Company" },
    });
    fireEvent.click(screen.getByRole("button", { name: /add contact/i }));
    expect(onAdd).toHaveBeenCalledWith(
      expect.objectContaining({ company: "Pond & Company", source: "manual_search" }),
    );
  });

  it("updates contact status", () => {
    const onUpdate = vi.fn();
    render(
      <ContactTracker
        contacts={[contact()]}
        onAdd={vi.fn()}
        onUpdate={onUpdate}
        onDelete={vi.fn()}
      />,
    );
    fireEvent.change(screen.getByLabelText(/status for jordan/i), {
      target: { value: "contacted" },
    });
    expect(onUpdate).toHaveBeenCalledWith("contact-1", { status: "contacted" });
  });

  it("deletes a contact", () => {
    const onDelete = vi.fn();
    render(
      <ContactTracker
        contacts={[contact()]}
        onAdd={vi.fn()}
        onUpdate={vi.fn()}
        onDelete={onDelete}
      />,
    );
    fireEvent.click(screen.getByRole("button", { name: /delete/i }));
    expect(onDelete).toHaveBeenCalledWith("contact-1");
  });

  it("sets a next follow-up date", () => {
    const onUpdate = vi.fn();
    render(
      <ContactTracker
        contacts={[contact()]}
        onAdd={vi.fn()}
        onUpdate={onUpdate}
        onDelete={vi.fn()}
      />,
    );
    fireEvent.change(screen.getByLabelText(/next follow-up for jordan/i), {
      target: { value: "2026-07-01" },
    });
    expect(onUpdate).toHaveBeenCalledWith("contact-1", {
      next_follow_up_at: "2026-07-01T09:00:00Z",
    });
  });
});
