import type {
  Contact,
  ContactCreate,
  ContactUpdate,
  NetworkingStrategy,
} from "../../types/networking";
import { ContactTracker } from "./ContactTracker";
import { FollowUpTimeline } from "./FollowUpTimeline";
import { LinkedinQueryList } from "./LinkedinQueryList";

type NetworkingPanelProps = {
  strategy: NetworkingStrategy | null;
  contacts: Contact[];
  onGenerate: () => void;
  onAddContact: (payload: ContactCreate) => void;
  onUpdateContact: (contactId: string, payload: ContactUpdate) => void;
  onDeleteContact: (contactId: string) => void;
};

export function NetworkingPanel({
  strategy,
  contacts,
  onGenerate,
  onAddContact,
  onUpdateContact,
  onDeleteContact,
}: NetworkingPanelProps): JSX.Element {
  return (
    <section className="space-y-4" aria-label="Networking">
      <div className="flex items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-slate-100">Networking</h3>
        <button
          type="button"
          className="rounded-md bg-surface-muted px-3 py-1.5 text-xs font-medium text-slate-100 hover:bg-surface-border"
          onClick={onGenerate}
        >
          Generate networking plan
        </button>
      </div>

      {strategy ? (
        <>
          <div className="space-y-1 text-xs text-slate-200">
            <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">
              Who to search for
            </h4>
            <ul className="list-inside list-disc">
              {strategy.who_to_search_for.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>

          <LinkedinQueryList queries={strategy.search_queries} />

          <div className="space-y-1 text-xs text-slate-200">
            <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">
              Message templates
            </h4>
            {strategy.message_templates.map((template) => (
              <div
                key={template.template_type}
                className="rounded-md border border-surface-border bg-surface-base p-2"
              >
                <p className="font-medium capitalize text-slate-100">
                  {template.template_type.replace(/_/g, " ")}
                </p>
                {template.subject ? (
                  <p className="text-slate-300">Subject: {template.subject}</p>
                ) : null}
                <p className="whitespace-pre-wrap">{template.body}</p>
              </div>
            ))}
          </div>

          <FollowUpTimeline steps={strategy.follow_up_timeline} contacts={contacts} />
        </>
      ) : (
        <p className="text-xs text-slate-400">
          Generate a networking plan to see manual search queries and outreach templates.
        </p>
      )}

      <ContactTracker
        contacts={contacts}
        onAdd={onAddContact}
        onUpdate={onUpdateContact}
        onDelete={onDeleteContact}
      />
    </section>
  );
}
