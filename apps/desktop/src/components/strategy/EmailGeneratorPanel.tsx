import type { EmailContent } from "../../types/strategy";
import { EmailTemplateCard } from "./EmailTemplateCard";

type EmailGeneratorPanelProps = {
  emails: EmailContent[];
  blockedEmailTypes: string[];
  lowFit: boolean;
};

function label(value: string): string {
  return value.replace(/_/g, " ");
}

export function EmailGeneratorPanel({
  emails,
  blockedEmailTypes,
  lowFit,
}: EmailGeneratorPanelProps): JSX.Element {
  return (
    <section className="space-y-3" aria-label="Email templates">
      <h3 className="text-sm font-semibold text-slate-100">Email templates</h3>

      {lowFit ? (
        <p className="rounded-md border border-amber-700/50 bg-amber-950/20 px-3 py-2 text-xs text-amber-100">
          Fit score is below 60. Apply-oriented emails are blocked. Only learning and
          networking outreach is available.
        </p>
      ) : null}

      {emails.length === 0 ? (
        <p className="text-xs text-slate-400">No email templates generated yet.</p>
      ) : (
        <div className="space-y-3">
          {emails.map((email) => (
            <EmailTemplateCard key={email.email_type} email={email} />
          ))}
        </div>
      )}

      {blockedEmailTypes.length > 0 ? (
        <div className="text-xs text-slate-400">
          <p className="font-medium text-slate-300">Blocked email types</p>
          <ul className="list-inside list-disc capitalize">
            {blockedEmailTypes.map((type) => (
              <li key={type}>{label(type)}</li>
            ))}
          </ul>
        </div>
      ) : null}
    </section>
  );
}
