import { useEffect, useMemo, useState } from "react";

import { Button } from "../common/Button";

type JsonValue = Record<string, unknown>;

type JsonEditorProps = {
  label: string;
  value: JsonValue | null;
  emptyMessage: string;
  onSave: (value: JsonValue) => void;
  onDirtyChange?: (dirty: boolean) => void;
};

function format(value: JsonValue | null): string {
  return value ? JSON.stringify(value, null, 2) : "";
}

export function JsonEditor({ label, value, emptyMessage, onSave, onDirtyChange }: JsonEditorProps): JSX.Element {
  const original = useMemo(() => format(value), [value]);
  const [text, setText] = useState(original);
  const [parseError, setParseError] = useState<string | null>(null);

  useEffect(() => {
    setText(original);
    setParseError(null);
  }, [original]);

  const dirty = value ? text !== original : false;

  useEffect(() => {
    onDirtyChange?.(dirty);
  }, [dirty, onDirtyChange]);

  if (!value) {
    return <p className="text-xs text-slate-400">{emptyMessage}</p>;
  }

  const handleChange = (next: string) => {
    setText(next);
    try {
      JSON.parse(next);
      setParseError(null);
    } catch (err) {
      setParseError(err instanceof Error ? err.message : "Invalid JSON");
    }
  };

  const handleSave = () => {
    try {
      const parsed = JSON.parse(text) as JsonValue;
      setParseError(null);
      onSave(parsed);
    } catch (err) {
      setParseError(err instanceof Error ? err.message : "Invalid JSON");
    }
  };

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-xs uppercase tracking-wide text-slate-400">{label}</span>
        <div className="flex items-center gap-2">
          {dirty ? (
            <span className="text-[11px] text-amber-300" data-testid="json-dirty">
              Unsaved changes
            </span>
          ) : null}
          <Button
            variant="primary"
            disabled={!dirty || parseError !== null}
            onClick={handleSave}
          >
            Save
          </Button>
        </div>
      </div>
      <textarea
        aria-label={`${label} editor`}
        value={text}
        spellCheck={false}
        onChange={(event) => handleChange(event.currentTarget.value)}
        className="h-64 w-full resize-y rounded-md border border-surface-border bg-surface-base px-3 py-2 font-mono text-xs text-slate-100 outline-none focus:ring focus:ring-accent-primary/40"
      />
      {parseError ? (
        <p role="alert" className="text-xs text-rose-300">
          Invalid JSON: {parseError}
        </p>
      ) : null}
    </div>
  );
}
