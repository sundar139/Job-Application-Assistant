import { useState } from "react";

import type {
  Contact,
  ContactCreate,
  ContactUpdate,
} from "../../types/networking";
import { Button } from "../common/Button";
import { ContactCard } from "./ContactCard";

type ContactTrackerProps = {
  contacts: Contact[];
  onAdd: (payload: ContactCreate) => void;
  onUpdate: (contactId: string, payload: ContactUpdate) => void;
  onDelete: (contactId: string) => void;
};

export function ContactTracker({
  contacts,
  onAdd,
  onUpdate,
  onDelete,
}: ContactTrackerProps): JSX.Element {
  const [name, setName] = useState("");
  const [company, setCompany] = useState("");
  const [role, setRole] = useState("");

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault();
    if (!company.trim()) {
      return;
    }
    onAdd({
      name: name.trim() || null,
      company: company.trim(),
      role_or_title: role.trim() || null,
      source: "manual_search",
      priority: "medium",
      status: "to_find",
    });
    setName("");
    setCompany("");
    setRole("");
  };

  return (
    <section className="space-y-3" aria-label="Contact tracker">
      <h3 className="text-sm font-semibold text-slate-100">Contact tracker</h3>

      <form className="space-y-2" onSubmit={handleSubmit} aria-label="Add contact">
        <input
          aria-label="Contact name"
          placeholder="Name (optional)"
          className="w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
        <input
          aria-label="Contact company"
          placeholder="Company"
          className="w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
          value={company}
          onChange={(event) => setCompany(event.target.value)}
        />
        <input
          aria-label="Contact role"
          placeholder="Role or title (optional)"
          className="w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
          value={role}
          onChange={(event) => setRole(event.target.value)}
        />
        <Button type="submit" variant="primary" disabled={!company.trim()}>
          Add contact
        </Button>
      </form>

      {contacts.length === 0 ? (
        <p className="text-xs text-slate-400">No contacts tracked yet.</p>
      ) : (
        <div className="space-y-2">
          {contacts.map((contact) => (
            <ContactCard
              key={contact.id}
              contact={contact}
              onUpdate={onUpdate}
              onDelete={onDelete}
            />
          ))}
        </div>
      )}
    </section>
  );
}
