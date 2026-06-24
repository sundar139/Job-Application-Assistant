import type { ClaimRisk } from "../../types/dashboard";

type ClaimRiskDashboardProps = {
  claimRisks: ClaimRisk[];
};

const RISK_TONE: Record<string, string> = {
  high: "border-rose-700/60 bg-rose-950/30 text-rose-100",
  medium: "border-amber-700/50 bg-amber-950/20 text-amber-100",
  low: "border-surface-border bg-surface-base text-slate-200",
};

export function ClaimRiskDashboard({ claimRisks }: ClaimRiskDashboardProps): JSX.Element {
  const elevated = claimRisks.filter((risk) => risk.risk_level !== "low");

  return (
    <section className="space-y-2" aria-label="Claim risk dashboard">
      <h3 className="text-sm font-semibold text-slate-100">Unsupported claim risks</h3>
      {claimRisks.length === 0 ? (
        <p className="text-xs text-slate-400">No claim risks recorded yet.</p>
      ) : (
        <>
          <p className="text-[11px] text-slate-400">
            {elevated.length} elevated of {claimRisks.length} assessed claims
          </p>
          <ul className="space-y-2">
            {claimRisks.map((risk, index) => (
              <li
                key={`${risk.source_field ?? "claim"}-${index}`}
                className={`rounded-md border px-3 py-2 text-xs ${RISK_TONE[risk.risk_level] ?? RISK_TONE.low}`}
                data-risk-level={risk.risk_level}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-medium">{risk.artifact_type.replace(/_/g, " ")}</span>
                  <span className="text-[11px] uppercase tracking-wide">
                    {risk.risk_level} risk
                  </span>
                </div>
                <p className="mt-1 text-slate-100">{risk.claim_text}</p>
                <p className="mt-1 text-slate-300">Reason: {risk.reason}</p>
                {risk.recommended_fix ? (
                  <p className="mt-1 text-slate-300">Fix: {risk.recommended_fix}</p>
                ) : null}
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}
