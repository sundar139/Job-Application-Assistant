import { useState } from "react";

import { Button } from "../common/Button";

type MessageComposerProps = {
  disabled?: boolean;
  onSend: (content: string) => void | Promise<void>;
  onUseAsJobDescription: (content: string) => void | Promise<void>;
};

export function MessageComposer({
  disabled,
  onSend,
  onUseAsJobDescription,
}: MessageComposerProps): JSX.Element {
  const [value, setValue] = useState("");

  const submitSend = async () => {
    if (!value.trim()) {
      return;
    }
    await onSend(value);
    setValue("");
  };

  const submitJd = async () => {
    if (!value.trim()) {
      return;
    }
    await onUseAsJobDescription(value);
    setValue("");
  };

  return (
    <div className="space-y-2 border-t border-surface-border pt-3">
      <textarea
        value={value}
        disabled={disabled}
        onChange={(event) => setValue(event.target.value)}
        placeholder="Paste a job description or write a note…"
        aria-label="Message composer"
        rows={3}
        className="w-full resize-none rounded-md border border-surface-border bg-surface-muted px-3 py-2 text-sm text-slate-100 outline-none focus:ring focus:ring-accent-primary/40 disabled:opacity-50"
      />
      <div className="flex items-center justify-end gap-2">
        <Button
          variant="secondary"
          disabled={disabled || !value.trim()}
          onClick={() => {
            void submitJd();
          }}
        >
          Use as job description
        </Button>
        <Button
          variant="primary"
          disabled={disabled || !value.trim()}
          onClick={() => {
            void submitSend();
          }}
        >
          Send
        </Button>
      </div>
    </div>
  );
}
