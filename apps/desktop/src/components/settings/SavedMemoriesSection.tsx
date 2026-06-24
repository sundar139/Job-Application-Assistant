import { useState } from "react";

import type { Memory, SavedMemories } from "../../types/settings";
import { Button } from "../common/Button";
import { Input } from "../common/Input";
import { TextSettingField } from "./SettingField";

type SavedMemoriesSectionProps = {
  value: SavedMemories;
  onChange: (changes: Partial<SavedMemories>) => void;
  memories: Memory[];
  onAddMemory: (key: string, value: string) => void;
  onRemoveMemory: (memoryId: string) => void;
};

function toList(value: string): string[] {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

export function SavedMemoriesSection({
  value,
  onChange,
  memories,
  onAddMemory,
  onRemoveMemory,
}: SavedMemoriesSectionProps): JSX.Element {
  const [memoryKey, setMemoryKey] = useState("");
  const [memoryValue, setMemoryValue] = useState("");

  return (
    <section aria-label="Saved memories" className="space-y-3">
      <h3 className="text-sm font-semibold text-slate-200">Saved Memories</h3>

      <TextSettingField
        label="Preferred résumé style"
        value={value.preferred_resume_style}
        onCommit={(next) => onChange({ preferred_resume_style: next })}
      />
      <TextSettingField
        label="Target roles (comma separated)"
        value={value.target_roles.join(", ")}
        onCommit={(next) => onChange({ target_roles: toList(next) })}
      />
      <TextSettingField
        label="Location preferences (comma separated)"
        value={value.location_preferences.join(", ")}
        onCommit={(next) => onChange({ location_preferences: toList(next) })}
      />
      <TextSettingField
        label="Work authorization wording"
        value={value.work_authorization_wording}
        onCommit={(next) => onChange({ work_authorization_wording: next })}
      />
      <TextSettingField
        label="Preferred project ordering"
        value={value.preferred_project_ordering}
        onCommit={(next) => onChange({ preferred_project_ordering: next })}
      />
      <TextSettingField
        label="Tone preferences"
        value={value.tone_preferences}
        onCommit={(next) => onChange({ tone_preferences: next })}
      />

      <label className="block space-y-1">
        <span className="text-xs uppercase tracking-wide text-slate-400">Default output mode</span>
        <select
          className="w-full rounded-md border border-surface-border bg-surface-muted px-3 py-2 text-sm text-slate-100 outline-none focus:ring focus:ring-accent-primary/40"
          value={value.default_output_mode}
          onChange={(event) => onChange({ default_output_mode: event.currentTarget.value })}
        >
          <option value="pdf">PDF</option>
          <option value="latex">LaTeX</option>
          <option value="both">Both</option>
        </select>
      </label>

      <div className="space-y-2 rounded-md border border-surface-border bg-surface-base p-3">
        <p className="text-xs uppercase tracking-wide text-slate-400">Additional memories</p>
        <ul className="space-y-1">
          {memories.map((memory) => (
            <li key={memory.id} className="flex items-center justify-between gap-2 text-xs">
              <span className="truncate text-slate-200">
                <span className="font-medium">{memory.key}</span>: {memory.value}
              </span>
              <button
                type="button"
                onClick={() => onRemoveMemory(memory.id)}
                aria-label={`Remove memory ${memory.key}`}
                className="text-slate-400 transition hover:text-rose-300"
              >
                Remove
              </button>
            </li>
          ))}
        </ul>
        <div className="flex flex-wrap items-center gap-2">
          <Input
            aria-label="Memory key"
            placeholder="key"
            value={memoryKey}
            className="max-w-[8rem]"
            onChange={(event) => setMemoryKey(event.currentTarget.value)}
          />
          <Input
            aria-label="Memory value"
            placeholder="value"
            value={memoryValue}
            className="flex-1"
            onChange={(event) => setMemoryValue(event.currentTarget.value)}
          />
          <Button
            variant="secondary"
            disabled={!memoryKey.trim()}
            onClick={() => {
              onAddMemory(memoryKey, memoryValue);
              setMemoryKey("");
              setMemoryValue("");
            }}
          >
            Add
          </Button>
        </div>
      </div>
    </section>
  );
}
