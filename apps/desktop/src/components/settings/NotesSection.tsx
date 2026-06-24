import { useState } from "react";

import type { Note } from "../../types/settings";
import { Button } from "../common/Button";

type NotesSectionProps = {
  notes: Note[];
  onAdd: (content: string) => void;
  onRemove: (noteId: string) => void;
};

export function NotesSection({ notes, onAdd, onRemove }: NotesSectionProps): JSX.Element {
  const [draft, setDraft] = useState("");

  return (
    <section aria-label="Notes" className="space-y-3">
      <h3 className="text-sm font-semibold text-slate-200">Notes</h3>
      <ul className="space-y-1">
        {notes.map((note) => (
          <li
            key={note.id}
            className="flex items-start justify-between gap-2 rounded-md border border-surface-border bg-surface-base px-3 py-2 text-xs text-slate-200"
          >
            <span className="whitespace-pre-wrap">{note.content}</span>
            <button
              type="button"
              onClick={() => onRemove(note.id)}
              aria-label="Remove note"
              className="text-slate-400 transition hover:text-rose-300"
            >
              Remove
            </button>
          </li>
        ))}
      </ul>
      <textarea
        value={draft}
        rows={2}
        aria-label="New note"
        placeholder="Reusable or job-specific note…"
        onChange={(event) => setDraft(event.currentTarget.value)}
        className="w-full resize-none rounded-md border border-surface-border bg-surface-muted px-3 py-2 text-sm text-slate-100 outline-none focus:ring focus:ring-accent-primary/40"
      />
      <div className="flex justify-end">
        <Button
          variant="secondary"
          disabled={!draft.trim()}
          onClick={() => {
            onAdd(draft);
            setDraft("");
          }}
        >
          Add note
        </Button>
      </div>
    </section>
  );
}
