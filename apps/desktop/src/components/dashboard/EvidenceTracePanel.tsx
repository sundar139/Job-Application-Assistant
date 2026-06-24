import { useState } from "react";

import type { EvidenceTrace } from "../../types/dashboard";

type EvidenceTracePanelProps = {
  traces: EvidenceTrace[];
};

const RISK_TONE: Record<string, string> = {
  high: "text-rose-300",
  medium: "text-amber-300",
  low: "text-emerald-300",
};

function TraceRow({ trace }: { trace: EvidenceTrace }): JSX.Element {
  const [open, setOpen] = useState(true);

  return (
    <li className="rounded-md border border-surface-border bg-surface-base p-2 text-xs">
      <button
        type="button"
        className="flex w-full items-center justify-between gap-2 text-left"
        aria-expanded={open}
        onClick={() => setOpen((value) => !value)}
      >
        <span className="font-medium text-slate-100">{trace.field_path}</span>
        <span className="text-slate-400">{open ? "Hide" : "Show"} evidence</span>
      </button>
      <p className="mt-1 text-slate-200">{trace.generated_text}</p>
      {trace.risk_level ? (
        <p className={`mt-1 ${RISK_TONE[trace.risk_level] ?? ""}`}>
          Risk: {trace.risk_level}
        </p>
      ) : null}
      {open ? (
        trace.sources.length > 0 ? (
          <ul className="mt-2 space-y-1">
            {trace.sources.map((source, index) => (
              <li key={index} className="rounded bg-surface-muted px-2 py-1">
                <span className="font-medium text-slate-200">
                  {source.source_filename ?? "source"}
                </span>
                {source.source_section ? (
                  <span className="text-slate-400"> · {source.source_section}</span>
                ) : null}
                <p className="mt-0.5 text-slate-300">{source.evidence_text}</p>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-2 text-amber-300">
            {trace.warning ?? "No supporting evidence found."}
          </p>
        )
      ) : null}
    </li>
  );
}

export function EvidenceTracePanel({ traces }: EvidenceTracePanelProps): JSX.Element {
  return (
    <section className="space-y-2" aria-label="Evidence trace panel">
      <h3 className="text-sm font-semibold text-slate-100">Evidence traces</h3>
      {traces.length === 0 ? (
        <p className="text-xs text-slate-400">No evidence traces recorded yet.</p>
      ) : (
        <ul className="space-y-2">
          {traces.map((trace, index) => (
            <TraceRow key={`${trace.field_path}-${index}`} trace={trace} />
          ))}
        </ul>
      )}
    </section>
  );
}
