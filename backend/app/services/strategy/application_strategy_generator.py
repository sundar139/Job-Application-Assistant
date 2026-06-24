from app.models.fit import FitReport, score_band_for
from app.models.resume import ResumeEvidenceSource
from app.models.strategy import ApplicationStrategy, StrategyGenerationRequest

_RECOMMENDATION_BY_BAND = {
    "low_fit": "do_not_apply_upskill_first",
    "borderline_fit": "selective_application",
    "good_fit": "apply",
    "strong_fit": "apply_with_networking",
}


def _selected_projects(request: StrategyGenerationRequest) -> list[str]:
    if request.resume_content is not None and request.resume_content.projects:
        return [item.name for item in request.resume_content.projects]
    if request.fit_report.top_project_candidates:
        return [item.project_name for item in request.fit_report.top_project_candidates]
    return [item.name for item in request.profile.projects[:4]]


def _evidence(projects: list[str]) -> list[ResumeEvidenceSource]:
    return [
        ResumeEvidenceSource(
            source_kind="fit_report",
            field_name="selected_project_names",
            source_value=name,
        )
        for name in projects
    ]


def generate_application_strategy(
    request: StrategyGenerationRequest,
) -> ApplicationStrategy:
    fit: FitReport = request.fit_report
    band = score_band_for(fit.overall_score)
    recommendation = _RECOMMENDATION_BY_BAND[band]
    company = (request.job_description.company_name or "the company").strip()
    title = (request.job_description.job_title or "the role").strip()
    projects = _selected_projects(request)

    strengths = [item for item in fit.strengths if item.strip()]
    gaps = [item for item in fit.critical_gaps if item.strip()]
    timeline = fit.timeline_estimate or "Standard application timeline of one to two weeks."

    warnings: list[str] = list(fit.warnings)

    if band == "low_fit":
        fit_summary = (
            f"Fit score {fit.overall_score:.1f} is below the application threshold for "
            f"{title} at {company}. Applying now is not recommended."
        )
        positioning = (
            "Focus on closing critical gaps before applying. Build targeted projects "
            "that demonstrate the required skills with verifiable outcomes."
        )
        submission_plan = [
            "Do not submit an application yet.",
            "Prioritize the gap-closing plan below before reconsidering this role.",
        ]
        follow_up_plan = [
            "Revisit this role after completing the upskilling milestones.",
            "Track progress against each critical gap before any outreach.",
        ]
        networking_summary = (
            "Use networking for learning only. Reach out to people in similar roles to "
            "understand required skills, not to request referrals."
        )
        materials = [
            "Gap-closing learning plan",
            "Skill-building project roadmap",
            "Updated portfolio once milestones are complete",
        ]
        gap_actions = gaps or ["Strengthen core skills required by the job description."]
        warnings.append(
            "Fit score is below 60. Apply-oriented strategy and submission emails are blocked."
        )
        strengths_to_emphasize = strengths or [
            "Identify transferable strengths to build on during upskilling."
        ]
        risks_and_gaps = [f"Close gap: {item}" for item in gap_actions]
        timeline = (
            fit.timeline_estimate
            or "Estimated three to six months of focused upskilling before reapplying."
        )
    else:
        fit_summary = (
            f"Fit score {fit.overall_score:.1f} supports a {band.replace('_', ' ')} "
            f"application for {title} at {company}."
        )
        positioning = (
            f"Position yourself around {strengths[0] if strengths else 'your core strengths'} "
            f"and the selected projects: {', '.join(projects)}."
        )
        submission_plan = [
            "Attach the generated resume and cover letter.",
            "Submit through the official application channel.",
            "Personalize the application_submission email before sending.",
        ]
        follow_up_plan = [
            "Send a recruiter follow-up email after five to seven business days.",
            "Send an application status follow-up if there is no response in two weeks.",
        ]
        networking_summary = (
            "Identify recruiters, hiring managers, and team members through manual search, "
            "then reach out using the provided message templates."
        )
        materials = [
            "Tailored resume",
            "Tailored cover letter",
            "Application submission email",
            "Follow-up email schedule",
        ]
        strengths_to_emphasize = strengths or [
            "Highlight the selected projects most relevant to the responsibilities."
        ]
        risks_and_gaps = [f"Address in interview: {item}" for item in gaps] or [
            "No critical gaps identified; reinforce strengths."
        ]

        if band == "borderline_fit":
            submission_plan.insert(0, "Apply selectively; weigh effort against fit risk.")
            risk_note = (
                "Borderline fit. Apply selectively and be ready to address remaining gaps."
            )
            warnings.append(risk_note)
            risks_and_gaps.insert(0, risk_note)
        if band == "strong_fit":
            networking_summary = (
                "Strong fit. Prioritize networking support: request referrals and connect "
                "with the hiring team using the provided manual search queries and templates."
            )
            follow_up_plan.append("Request a referral from a warm contact where appropriate.")

    return ApplicationStrategy(
        fit_summary=fit_summary,
        application_recommendation=recommendation,
        positioning_statement=positioning,
        strengths_to_emphasize=strengths_to_emphasize,
        risks_and_gaps=risks_and_gaps,
        submission_plan=submission_plan,
        follow_up_plan=follow_up_plan,
        networking_plan_summary=networking_summary,
        materials_checklist=materials,
        timeline=timeline,
        warnings=warnings,
        evidence_sources=_evidence(projects),
    )
