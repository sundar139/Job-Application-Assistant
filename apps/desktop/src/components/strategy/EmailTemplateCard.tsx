import { useState } from "react";

import { copyToClipboard } from "../../lib/clipboard";
import type { EmailContent } from "../../types/strategy";
import { Button } from "../common/Button";
import { StrategyValidationWarnings } from "./StrategyValidationWarnings";

type EmailTemplateCardProps = {
  email: EmailContent;
};

function emailToText(email: EmailContent): string {
  return [
    `Subject: ${email.subject}`,
    "",
    email.greeting,
    "",
    email.body,
    "",
    email.closing,
  ].join("\n");
}

function emailTypeLabel(value: string): string {
  return value.replace(/_/g, " ");
}

export function EmailTemplateCard({ email }: EmailTemplateCardProps): JSX.Element {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    const ok = await copyToClipboard(emailToText(email));
    setCopied(ok);
  };

  return (
    <article
      className="space-y-2 rounded-md border border-surface-border bg-surface-base p-3"
      aria-label={`Email template ${emailTypeLabel(email.email_type)}`}
    >
      <header className="flex items-center justify-between gap-2">
        <h4 className="text-sm font-semibold capitalize text-slate-100">
          {emailTypeLabel(email.email_type)}
        </h4>
        <Button type="button" variant="secondary" onClick={handleCopy}>
          {copied ? "Copied" : "Copy email"}
        </Button>
      </header>

      <dl className="space-y-1 text-xs text-slate-200">
        <div>
          <dt className="font-medium text-slate-100">Subject</dt>
          <dd>
            {email.subject}{" "}
            <span className="text-slate-400">({email.subject.length} chars)</span>
          </dd>
        </div>
        <div>
          <dt className="font-medium text-slate-100">Greeting</dt>
          <dd>{email.greeting}</dd>
        </div>
        <div>
          <dt className="font-medium text-slate-100">Body</dt>
          <dd className="whitespace-pre-wrap">{email.body}</dd>
          <dd className="text-slate-400">{email.word_count} words</dd>
        </div>
        <div>
          <dt className="font-medium text-slate-100">Closing</dt>
          <dd className="whitespace-pre-wrap">{email.closing}</dd>
        </div>
        <div>
          <dt className="font-medium text-slate-100">Placeholders</dt>
          <dd className="flex flex-wrap gap-1">
            {email.placeholders.map((placeholder) => (
              <span
                key={placeholder}
                className="rounded bg-surface-muted px-1.5 py-0.5 text-[11px] text-slate-200"
              >
                {placeholder}
              </span>
            ))}
          </dd>
        </div>
      </dl>

      <StrategyValidationWarnings result={email.validation_result} />
    </article>
  );
}
