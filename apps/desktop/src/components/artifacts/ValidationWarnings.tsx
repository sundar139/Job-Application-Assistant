import type { ValidationWarning } from "../../types/artifacts";
import type { ClaimRisk } from "../../types/dashboard";

const RISK_TONE: Record<string, string> = {
  high: "border-rose-700/60 bg-rose-950/30 text-rose-100",
  medium: "border-amber-700/50 bg-amber-950/20 text-amber-100",
  low: "border-surface-border bg-surface-base text-slate-200",
};

type ValidationWarningsProps = {
  warnings: ValidationWarning[];
  claimRisks?: ClaimRisk[];
};

function ClaimRiskList({ claimRisks }: { claimRisks: ClaimRisk[] }): JSX.Element | null {
  const elevated = claimRisks.filter((risk) => risk.risk_level !== "low");
  if (elevated.length === 0) {
    return null;
  }
  return (
    <div className="space-y-2" aria-label="Claim risks">
      <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">
        Claim risks
      </h4>
      <ul className="space-y-2">
        {elevated.map((risk, index) => (
          <li
            key={`${risk.source_field ?? "claim"}-${index}`}
            data-risk-level={risk.risk_level}
            className={`rounded-md border px-3 py-2 text-xs ${RISK_TONE[risk.risk_level] ?? RISK_TONE.low}`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="font-medium">{risk.source_field ?? risk.artifact_type}</span>
              <span className="text-[11px] uppercase tracking-wide">{risk.risk_level} risk</span>
            </div>
            <p className="mt-1 text-slate-100">{risk.claim_text}</p>
            <p className="mt-1 text-slate-300">Reason: {risk.reason}</p>
            {risk.recommended_fix ? (
              <p className="mt-1 text-slate-300">Fix: {risk.recommended_fix}</p>
            ) : null}
            {risk.evidence_sources && risk.evidence_sources.length > 0 ? (
              <p className="mt-1 text-slate-400">
                Evidence:{" "}
                {risk.evidence_sources[0].source_filename ??
                  risk.evidence_sources[0].field_name ??
                  "source"}
              </p>
            ) : null}
          </li>
        ))}
      </ul>
    </div>
  );
}

export function ValidationWarnings({
  warnings,
  claimRisks = [],
}: ValidationWarningsProps): JSX.Element {
  return (
    <div className="space-y-3">
      {warnings.length === 0 ? (
        <p className="text-xs text-emerald-300">No validation warnings.</p>
      ) : (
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
      )}
      <ClaimRiskList claimRisks={claimRisks} />
    </div>
  );
}
