import type { Contact, FollowUpStep } from "../../types/networking";

type FollowUpTimelineProps = {
  steps: FollowUpStep[];
  contacts: Contact[];
};

export function FollowUpTimeline({ steps, contacts }: FollowUpTimelineProps): JSX.Element {
  const upcoming = contacts
    .filter((contact) => contact.next_follow_up_at)
    .sort((a, b) =>
      (a.next_follow_up_at ?? "").localeCompare(b.next_follow_up_at ?? ""),
    );

  return (
    <section className="space-y-2" aria-label="Follow-up timeline">
      <h3 className="text-sm font-semibold text-slate-100">Follow-up timeline</h3>
      <ol className="space-y-1 text-xs text-slate-200">
        {steps.map((step, index) => (
          <li key={`${step.timing}-${index}`} className="flex gap-2">
            <span className="w-16 shrink-0 font-medium text-slate-300">{step.timing}</span>
            <span>{step.action}</span>
          </li>
        ))}
      </ol>

      {upcoming.length > 0 ? (
        <div className="space-y-1">
          <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">
            Next contact follow-ups
          </h4>
          <ul className="space-y-0.5 text-xs text-slate-200">
            {upcoming.map((contact) => (
              <li key={contact.id}>
                <span className="font-medium">{contact.name ?? contact.company}</span> ·{" "}
                {contact.next_follow_up_at}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
    </section>
  );
}
