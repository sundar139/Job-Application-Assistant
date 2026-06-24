import { useState } from "react";

import { CONTACT_STATUSES, type Contact, type ContactUpdate } from "../../types/networking";
import { Button } from "../common/Button";

type ContactCardProps = {
  contact: Contact;
  onUpdate: (contactId: string, payload: ContactUpdate) => void;
  onDelete: (contactId: string) => void;
};

export function ContactCard({ contact, onUpdate, onDelete }: ContactCardProps): JSX.Element {
  const [notes, setNotes] = useState(contact.notes ?? "");
  const [followUp, setFollowUp] = useState(
    contact.next_follow_up_at ? contact.next_follow_up_at.slice(0, 10) : "",
  );

  const label = contact.name ?? contact.role_or_title ?? contact.company;

  return (
    <article
      className="space-y-2 rounded-md border border-surface-border bg-surface-base p-3"
      aria-label={`Contact ${label}`}
    >
      <header className="flex items-center justify-between gap-2">
        <div>
          <h4 className="text-sm font-semibold text-slate-100">{label}</h4>
          <p className="text-[11px] text-slate-400">
            {contact.company}
            {contact.role_or_title ? ` · ${contact.role_or_title}` : ""}
          </p>
        </div>
        <Button type="button" variant="danger" onClick={() => onDelete(contact.id)}>
          Delete
        </Button>
      </header>

      <label className="block text-xs text-slate-300">
        Status
        <select
          aria-label={`Status for ${label}`}
          className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
          value={contact.status}
          onChange={(event) =>
            onUpdate(contact.id, { status: event.target.value as Contact["status"] })
          }
        >
          {CONTACT_STATUSES.map((status) => (
            <option key={status} value={status}>
              {status.replace(/_/g, " ")}
            </option>
          ))}
        </select>
      </label>

      <label className="block text-xs text-slate-300">
        Notes
        <textarea
          aria-label={`Notes for ${label}`}
          className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
          rows={2}
          value={notes}
          onChange={(event) => setNotes(event.target.value)}
          onBlur={() => {
            if (notes !== (contact.notes ?? "")) {
              onUpdate(contact.id, { notes });
            }
          }}
        />
      </label>

      <label className="block text-xs text-slate-300">
        Next follow-up
        <input
          type="date"
          aria-label={`Next follow-up for ${label}`}
          className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
          value={followUp}
          onChange={(event) => {
            const value = event.target.value;
            setFollowUp(value);
            onUpdate(contact.id, {
              next_follow_up_at: value ? `${value}T09:00:00Z` : null,
            });
          }}
        />
      </label>
    </article>
  );
}
