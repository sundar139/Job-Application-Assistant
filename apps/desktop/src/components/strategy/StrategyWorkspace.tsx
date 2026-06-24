import { useState } from "react";

import { useNetworking } from "../../hooks/useNetworking";
import { useStrategy } from "../../hooks/useStrategy";
import { isLowFit } from "../../types/strategy";
import { Button } from "../common/Button";
import { ErrorBanner } from "../common/ErrorBanner";
import { EmailGeneratorPanel } from "./EmailGeneratorPanel";
import { InterviewPrepPanel } from "./InterviewPrepPanel";
import { NetworkingPanel } from "./NetworkingPanel";
import { StrategySummary } from "./StrategySummary";

type StrategyWorkspaceProps = {
  chatId: string | null;
};

type WorkspaceTab = "summary" | "emails" | "interview" | "networking";

const TABS: Array<{ id: WorkspaceTab; label: string }> = [
  { id: "summary", label: "Strategy" },
  { id: "emails", label: "Emails" },
  { id: "interview", label: "Interview prep" },
  { id: "networking", label: "Networking" },
];

export function StrategyWorkspace({ chatId }: StrategyWorkspaceProps): JSX.Element {
  const strategy = useStrategy(chatId);
  const networking = useNetworking(chatId);
  const [active, setActive] = useState<WorkspaceTab>("summary");

  if (!chatId) {
    return (
      <p className="text-xs text-slate-400">Select a chat to build an application strategy.</p>
    );
  }

  const pkg = strategy.strategyPackage;
  const lowFit = isLowFit(pkg);

  return (
    <section className="space-y-3" aria-label="Strategy workspace">
      <div className="flex items-center justify-between gap-2">
        <h2 className="text-sm font-semibold text-slate-100">Application strategy</h2>
        <Button
          type="button"
          variant="primary"
          onClick={() => void strategy.generate()}
          disabled={strategy.loading}
        >
          {strategy.loading ? "Generating…" : "Generate strategy"}
        </Button>
      </div>

      {strategy.error ? <ErrorBanner message={strategy.error} /> : null}

      {!pkg ? (
        <p className="text-xs text-slate-400">
          Generate an application strategy after fit analysis, résumé, and cover letter are ready.
        </p>
      ) : (
        <>
          <div role="tablist" aria-label="Strategy sections" className="flex flex-wrap gap-1">
            {TABS.map((tab) => (
              <button
                key={tab.id}
                type="button"
                role="tab"
                aria-selected={tab.id === active}
                onClick={() => setActive(tab.id)}
                className={`rounded-md px-2.5 py-1 text-xs font-medium transition ${
                  tab.id === active
                    ? "bg-accent-primary text-white"
                    : "bg-surface-muted text-slate-300 hover:bg-surface-border"
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {active === "summary" ? <StrategySummary pkg={pkg} /> : null}

          {active === "emails" ? (
            <EmailGeneratorPanel
              emails={pkg.emails}
              blockedEmailTypes={[]}
              lowFit={lowFit}
            />
          ) : null}

          {active === "interview" ? <InterviewPrepPanel prep={pkg.interview_prep} /> : null}

          {active === "networking" ? (
            <NetworkingPanel
              strategy={networking.networkingStrategy ?? pkg.networking_strategy}
              contacts={networking.contacts}
              onGenerate={() => void networking.generate()}
              onAddContact={(payload) => void networking.addContact(payload)}
              onUpdateContact={(id, payload) => void networking.editContact(id, payload)}
              onDeleteContact={(id) => void networking.removeContactById(id)}
            />
          ) : null}
        </>
      )}
    </section>
  );
}
