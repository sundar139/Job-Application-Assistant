import type { InterviewPrep } from "../../types/strategy";

type InterviewPrepPanelProps = {
  prep: InterviewPrep;
};

type Section = {
  title: string;
  items: string[];
};

function QuestionList({ title, items }: Section): JSX.Element | null {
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

export function InterviewPrepPanel({ prep }: InterviewPrepPanelProps): JSX.Element {
  const sections: Section[] = [
    { title: "Screening questions", items: prep.likely_screening_questions },
    { title: "Technical questions", items: prep.technical_questions },
    { title: "Behavioral questions", items: prep.behavioral_questions },
    { title: "Project deep dive", items: prep.project_deep_dive_questions },
    { title: "Company and role", items: prep.company_role_questions },
    { title: "Risk and gap questions", items: prep.risk_questions },
    { title: "Questions to ask", items: prep.questions_to_ask_interviewer },
    { title: "Talking points", items: prep.answer_talking_points },
    { title: "Preparation checklist", items: prep.preparation_checklist },
  ];

  return (
    <section className="space-y-3" aria-label="Interview preparation">
      <h3 className="text-sm font-semibold text-slate-100">Interview preparation</h3>
      <div className="space-y-3">
        {sections.map((section) => (
          <QuestionList key={section.title} title={section.title} items={section.items} />
        ))}
      </div>
    </section>
  );
}
