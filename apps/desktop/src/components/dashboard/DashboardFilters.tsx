import type { DashboardFilter } from "../../types/dashboard";

type DashboardFiltersProps = {
  filters: DashboardFilter;
  onChange: (key: keyof DashboardFilter, value: string | null) => void;
  onReset: () => void;
};

const SCORE_BANDS = ["low_fit", "borderline_fit", "good_fit", "strong_fit"];
const STATUSES = ["success", "warning", "failed", "blocked", "skipped"];
const STAGES = [
  "document_upload",
  "structured_extraction",
  "fit_analysis",
  "resume_generation",
  "cover_letter_generation",
  "latex_rendering",
  "strategy_generation",
  "networking_generation",
  "user_json_edit",
  "validation_run",
  "full_application_package",
];

export function DashboardFilters({
  filters,
  onChange,
  onReset,
}: DashboardFiltersProps): JSX.Element {
  return (
    <section
      className="space-y-2 rounded-md border border-surface-border bg-surface-base p-3"
      aria-label="Dashboard filters"
    >
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-100">Filters</h3>
        <button
          type="button"
          className="text-xs text-slate-400 hover:text-slate-200"
          onClick={onReset}
        >
          Reset
        </button>
      </div>
      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
        <label className="text-xs text-slate-300">
          Company
          <input
            aria-label="Filter company"
            className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
            value={filters.company ?? ""}
            onChange={(event) => onChange("company", event.target.value)}
          />
        </label>
        <label className="text-xs text-slate-300">
          Job title
          <input
            aria-label="Filter job title"
            className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
            value={filters.job_title ?? ""}
            onChange={(event) => onChange("job_title", event.target.value)}
          />
        </label>
        <label className="text-xs text-slate-300">
          Score band
          <select
            aria-label="Filter score band"
            className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
            value={filters.score_band ?? ""}
            onChange={(event) => onChange("score_band", event.target.value || null)}
          >
            <option value="">All</option>
            {SCORE_BANDS.map((band) => (
              <option key={band} value={band}>
                {band.replace(/_/g, " ")}
              </option>
            ))}
          </select>
        </label>
        <label className="text-xs text-slate-300">
          Status
          <select
            aria-label="Filter status"
            className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
            value={filters.status ?? ""}
            onChange={(event) => onChange("status", event.target.value || null)}
          >
            <option value="">All</option>
            {STATUSES.map((status) => (
              <option key={status} value={status}>
                {status}
              </option>
            ))}
          </select>
        </label>
        <label className="text-xs text-slate-300">
          Metric stage
          <select
            aria-label="Filter stage"
            className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
            value={filters.stage ?? ""}
            onChange={(event) => onChange("stage", event.target.value || null)}
          >
            <option value="">All</option>
            {STAGES.map((stage) => (
              <option key={stage} value={stage}>
                {stage.replace(/_/g, " ")}
              </option>
            ))}
          </select>
        </label>
        <label className="text-xs text-slate-300">
          From date
          <input
            type="date"
            aria-label="Filter date from"
            className="mt-1 w-full rounded-md border border-surface-border bg-surface-muted px-2 py-1 text-xs text-slate-100"
            value={filters.date_from ? filters.date_from.slice(0, 10) : ""}
            onChange={(event) =>
              onChange("date_from", event.target.value ? `${event.target.value}T00:00:00Z` : null)
            }
          />
        </label>
      </div>
    </section>
  );
}
