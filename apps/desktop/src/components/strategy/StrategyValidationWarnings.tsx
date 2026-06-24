import type { EmailValidationResult } from "../../types/strategy";

const RISK_TONE: Record<string, string> = {
  high: "border-rose-700/60 bg-rose-950/30 text-rose-100",
  medium: "border-amber-700/50 bg-amber-950/20 text-amber-100",
  low: "border-surface-border bg-surface-base text-slate-200",
};

type StrategyValidationWarningsProps = {
  result: EmailValidationResult;
};

export function StrategyValidationWarnings({
  result,
}: StrategyValidationWarningsProps): JSX.Element {
  const failed = result.checks.filter((check) => check.status === "fail");

  if (result.is_valid && failed.length === 0 && result.warnings.length === 0) {
    return <p className="text-xs text-emerald-300">No validation warnings.</p>;
  }

  return (
    <div className="space-y-2" aria-label="Email validation warnings">
      {failed.map((check, index) => (
        <div
          key={`${check.check_id}-${index}`}
          className={`rounded-md border px-3 py-2 text-xs ${RISK_TONE[check.risk_level] ?? RISK_TONE.low}`}
        >
          <span className="font-medium">{check.check_id}</span>
          <p className="mt-1">{check.message}</p>
        </div>
      ))}
      {result.warnings.map((warning, index) => (
        <p key={`warning-${index}`} className="text-xs text-amber-200">
          {warning}
        </p>
      ))}
    </div>
  );
}
