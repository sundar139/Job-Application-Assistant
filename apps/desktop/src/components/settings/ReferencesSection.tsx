import { useState } from "react";

import type { Reference } from "../../types/settings";
import { Button } from "../common/Button";
import { Input } from "../common/Input";

type ReferencesSectionProps = {
  references: Reference[];
  onAdd: (sourceType: string, sourceValue: string) => void;
  onRemove: (referenceId: string) => void;
};

const REFERENCE_TYPES = [
  "base_resume",
  "projects",
  "experience",
  "resume_template",
  "cover_letter_template",
  "portfolio",
  "github",
  "publication",
];

export function ReferencesSection({ references, onAdd, onRemove }: ReferencesSectionProps): JSX.Element {
  const [type, setType] = useState(REFERENCE_TYPES[0]);
  const [val, setVal] = useState("");

  return (
    <section aria-label="References" className="space-y-3">
      <h3 className="text-sm font-semibold text-slate-200">References</h3>
      <ul className="space-y-1">
        {references.map((reference) => (
          <li
            key={reference.id}
            className="flex items-center justify-between gap-2 rounded-md border border-surface-border bg-surface-base px-3 py-2 text-xs text-slate-200"
          >
            <span className="truncate">
              <span className="font-medium">{reference.source_type}</span>: {reference.source_value}
            </span>
            <button
              type="button"
              onClick={() => onRemove(reference.id)}
              aria-label="Remove reference"
              className="text-slate-400 transition hover:text-rose-300"
            >
              Remove
            </button>
          </li>
        ))}
      </ul>
      <div className="flex flex-wrap items-center gap-2">
        <select
          aria-label="Reference type"
          value={type}
          onChange={(event) => setType(event.currentTarget.value)}
          className="rounded-md border border-surface-border bg-surface-muted px-3 py-2 text-sm text-slate-100 outline-none focus:ring focus:ring-accent-primary/40"
        >
          {REFERENCE_TYPES.map((option) => (
            <option key={option} value={option}>
              {option.replace(/_/g, " ")}
            </option>
          ))}
        </select>
        <Input
          aria-label="Reference value"
          placeholder="value or URL"
          value={val}
          className="flex-1"
          onChange={(event) => setVal(event.currentTarget.value)}
        />
        <Button
          variant="secondary"
          disabled={!val.trim()}
          onClick={() => {
            onAdd(type, val);
            setVal("");
          }}
        >
          Add
        </Button>
      </div>
    </section>
  );
}
