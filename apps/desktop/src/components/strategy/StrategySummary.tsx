import type { StrategyPackage } from "../../types/strategy";

type StrategySummaryProps = {
  pkg: StrategyPackage;
};

function StringList({ title, items }: { title: string; items: string[] }): JSX.Element | null {
  if (items.length === 0) {
    return null;
  }
  return (
    <div className="space-y-1">
      <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">{title}</h4>
      <ul className="list-inside list-disc space-y-0.5 text-xs text-slate-200">
        {items.map((item, index) => (
          <li key={`${title}-${index}`}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

export function StrategySummary({ pkg }: StrategySummaryProps): JSX.Element {
  const strategy = pkg.application_strategy;

  return (
    <section className="space-y-3" aria-label="Application strategy summary">
      <div className="space-y-1">
        <h3 className="text-sm font-semibold text-slate-100">
          {pkg.job_title} · {pkg.company_name}
        </h3>
        <p className="text-xs text-slate-300">
          Score {Math.round(pkg.overall_score)} · {pkg.score_band.replace(/_/g, " ")}
        </p>
        <p
          className="text-sm font-medium capitalize text-accent-primary"
          aria-label="Application recommendation"
        >
          Recommendation: {strategy.application_recommendation.replace(/_/g, " ")}
        </p>
        <p className="text-xs text-slate-200">{strategy.fit_summary}</p>
        <p className="text-xs text-slate-200">{strategy.positioning_statement}</p>
      </div>

      <StringList title="Strengths to emphasize" items={strategy.strengths_to_emphasize} />
      <StringList title="Risks and gaps" items={strategy.risks_and_gaps} />
      <StringList title="Submission plan" items={strategy.submission_plan} />
      <StringList title="Follow-up plan" items={strategy.follow_up_plan} />
      <StringList title="Materials checklist" items={strategy.materials_checklist} />

      <div className="space-y-1">
        <h4 className="text-xs font-semibold uppercase tracking-wide text-slate-300">Timeline</h4>
        <p className="text-xs text-slate-200">{strategy.timeline}</p>
      </div>

      <StringList title="Warnings" items={strategy.warnings} />
    </section>
  );
}
