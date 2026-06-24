import type { ValidationWarning } from "../../types/artifacts";

const RISK_TONE: Record<string, string> = {
  high: "border-rose-700/60 bg-rose-950/30 text-rose-100",
  medium: "border-amber-700/50 bg-amber-950/20 text-amber-100",
  low: "border-surface-border bg-surface-base text-slate-200",
};

type ValidationWarningsProps = {
  warnings: ValidationWarning[];
};

export function ValidationWarnings({ warnings }: ValidationWarningsProps): JSX.Element {
  if (warnings.length === 0) {
    return <p className="text-xs text-emerald-300">No validation warnings.</p>;
  }

  return (
    <ul className="space-y-2" aria-label="Validation warnings">
      {warnings.map((warning, index) => (
        <li
          key={`${warning.check_id ?? "warning"}-${index}`}
          className={`rounded-md border px-3 py-2 text-xs ${RISK_TONE[warning.risk_level ?? "low"] ?? RISK_TONE.low}`}
        >
          <div className="flex items-center justify-between gap-2">
            <span className="font-medium">{warning.check_id ?? "validation"}</span>
            <span className="flex items-center gap-2 text-[11px] uppercase tracking-wide">
              {warning.status ? <span>{warning.status}</span> : null}
              {warning.risk_level ? <span>· {warning.risk_level} risk</span> : null}
            </span>
          </div>
          <p className="mt-1">{warning.message}</p>
          {warning.recommended_fix ? (
            <p className="mt-1 text-slate-300">Fix: {warning.recommended_fix}</p>
          ) : null}
        </li>
      ))}
    </ul>
  );
}
