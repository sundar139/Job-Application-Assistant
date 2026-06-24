import { useEffect, useState } from "react";

import { Input } from "../common/Input";

type TextSettingFieldProps = {
  label: string;
  value: string;
  placeholder?: string;
  onCommit: (value: string) => void;
};

/**
 * Text field that mirrors the persisted value locally and commits on blur, so
 * persistence is not triggered on every keystroke.
 */
export function TextSettingField({ label, value, placeholder, onCommit }: TextSettingFieldProps): JSX.Element {
  const [draft, setDraft] = useState(value);

  useEffect(() => {
    setDraft(value);
  }, [value]);

  return (
    <label className="block space-y-1">
      <span className="text-xs uppercase tracking-wide text-slate-400">{label}</span>
      <Input
        value={draft}
        placeholder={placeholder}
        onChange={(event) => setDraft(event.currentTarget.value)}
        onBlur={() => {
          if (draft !== value) {
            onCommit(draft);
          }
        }}
      />
    </label>
  );
}
