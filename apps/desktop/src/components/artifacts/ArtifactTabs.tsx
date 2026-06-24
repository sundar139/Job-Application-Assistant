export type ArtifactTabId =
  | "fit"
  | "resume"
  | "cover_letter"
  | "rendering"
  | "validation"
  | "strategy"
  | "dashboard";

export type ArtifactTab = {
  id: ArtifactTabId;
  label: string;
};

type ArtifactTabsProps = {
  tabs: ArtifactTab[];
  active: ArtifactTabId;
  onSelect: (id: ArtifactTabId) => void;
};

export function ArtifactTabs({ tabs, active, onSelect }: ArtifactTabsProps): JSX.Element {
  return (
    <div role="tablist" aria-label="Artifacts" className="flex flex-wrap gap-1 border-b border-surface-border pb-2">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          type="button"
          role="tab"
          aria-selected={tab.id === active}
          onClick={() => onSelect(tab.id)}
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
  );
}
