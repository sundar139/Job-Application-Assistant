from datetime import UTC, datetime

from app.models.email import (
    EMAIL_TYPES,
    EmailContent,
    EmailGenerationResponse,
    EmailValidationResult,
    count_words,
)
from app.models.resume import ResumeEvidenceSource
from app.models.strategy import StrategyGenerationRequest
from app.services.strategy.email_validator import validate_email_against_sources

SUBJECT_MAX_LENGTH = 50

# Email types that are reframed (or blocked) when fit is low.
LOW_FIT_ALLOWED_EMAIL_TYPES = (
    "networking",
    "alumni_outreach",
)


def _clamp_subject(subject: str, fallback: str) -> str:
    if len(subject) <= SUBJECT_MAX_LENGTH:
        return subject
    if len(fallback) <= SUBJECT_MAX_LENGTH:
        return fallback
    return fallback[:SUBJECT_MAX_LENGTH].rstrip()


def _strength_phrase(fit_strengths: list[str]) -> str:
    supported = [item.strip() for item in fit_strengths if item.strip()]
    if not supported:
        return "delivering reliable, production-grounded engineering outcomes"
    return supported[0]


def _evidence_for(projects: list[str]) -> list[ResumeEvidenceSource]:
    return [
        ResumeEvidenceSource(
            source_kind="resume",
            field_name="selected_project_names",
            source_value=name,
        )
        for name in projects
    ]


def _build_email(
    *,
    email_type: str,
    subject: str,
    fallback_subject: str,
    greeting: str,
    body: str,
    closing: str,
    placeholders: list[str],
    company: str,
    title: str,
    projects: list[str],
    request: StrategyGenerationRequest,
    supported_metrics: list[str],
) -> EmailContent:
    email = EmailContent(
        email_type=email_type,
        subject=_clamp_subject(subject, fallback_subject),
        greeting=greeting,
        body=body,
        closing=closing,
        placeholders=placeholders,
        company_name=company,
        job_title=title,
        selected_project_names=list(projects),
        evidence_sources=_evidence_for(projects),
        validation_result=EmailValidationResult(is_valid=True),
        word_count=count_words(body),
        generated_at=datetime.now(UTC),
        chat_id=request.chat_id,
        fit_report_id=request.fit_report.id,
        cover_letter_content_id=request.cover_letter_content_id,
    )
    validation = validate_email_against_sources(
        email,
        job_description=request.job_description,
        resume_content=request.resume_content,
        fit_report=request.fit_report,
        supported_metrics=supported_metrics,
    )
    return email.model_copy(update={"validation_result": validation})


def _bodies(
    *,
    company: str,
    title: str,
    candidate: str,
    projects: list[str],
    strength: str,
    low_fit: bool,
) -> dict[str, str]:
    p1 = projects[0] if projects else "my flagship project"
    p2 = projects[1] if len(projects) > 1 else p1

    return {
        "application_submission": (
            f"I am writing to apply for the {title} role at {company}. "
            f"My background centers on {strength}, and I am confident I can "
            f"contribute to your team from day one. Two efforts that map closely "
            f"to this role are {p1} and {p2}, where I designed, built, and "
            f"shipped grounded solutions end to end. In each, I owned the work "
            f"from requirements through delivery, collaborated with stakeholders, "
            f"and held a high bar for reliability and clear communication. I have "
            f"attached my resume so you can review the full details of my "
            f"experience and the supporting projects. The responsibilities in "
            f"your posting align directly with how I already work, and I would "
            f"bring the same disciplined, evidence-driven approach to {company}. "
            f"I would welcome the chance to discuss how my experience fits your "
            f"needs. Please feel free to reach me at [Your Phone Number] to "
            f"arrange a conversation at your convenience. Thank you for "
            f"considering my application; I look forward to the opportunity to "
            f"speak with you and learn more about the goals of your team."
        ),
        "recruiter_follow_up": (
            f"I am following up on my application for the {title} role at "
            f"{company}, submitted on [Date]. I remain very interested in the "
            f"opportunity and wanted to reaffirm my enthusiasm for joining your "
            f"team. My experience is centered on {strength}, and projects such "
            f"as {p1} and {p2} demonstrate how I deliver dependable, "
            f"well-documented outcomes. I understand hiring processes take time, "
            f"and I appreciate the effort involved in reviewing candidates "
            f"carefully. I would be glad to provide any additional materials, "
            f"references, or context that would help your evaluation. My resume "
            f"is attached again for convenience so everything is in one place. "
            f"If it would be helpful, I am happy to schedule a brief call to "
            f"answer questions about my background and how it maps to this role. "
            f"Please let me know whether there is any further information you "
            f"need from me. Thank you for your time and consideration, and I "
            f"look forward to hearing about the next steps in the process."
        ),
        "networking": (
            f"I am exploring opportunities related to the {title} space and came "
            f"across {company} while researching teams doing work I admire. I am "
            f"reaching out to learn more about your experience and the kind of "
            f"problems your team focuses on. My own work centers on {strength}, "
            f"including projects such as {p1} and {p2}, which I built and shipped "
            f"end to end. I am not asking for anything beyond a short "
            f"conversation; I would value your perspective on the field and on "
            f"{company} specifically. If you have ten or fifteen minutes in the "
            f"coming weeks, I would be grateful for the chance to hear how you "
            f"approach your work and what you have learned along the way. I am "
            f"happy to work entirely around your schedule and to keep the "
            f"conversation brief and focused. Thank you for considering my "
            f"request; even a few pointers would mean a great deal as I continue "
            f"to grow. I look forward to the possibility of connecting and "
            f"learning from your experience."
        ),
        "referral_request": (
            f"I hope you are doing well. I am applying for the {title} role at "
            f"{company} and noticed our paths overlap, so I wanted to ask whether "
            f"you might be open to referring me. My background is focused on "
            f"{strength}, and projects such as {p1} and {p2} show how I deliver "
            f"reliable, grounded results from start to finish. I have attached my "
            f"resume so you can review the details and decide whether a referral "
            f"feels appropriate. I completely understand if you are not able to, "
            f"and there is no pressure at all. If you are comfortable, a referral "
            f"would help my application reach the right people on the team. I am "
            f"glad to provide any additional information that would make this "
            f"easier for you, including a short summary of why I am a strong fit "
            f"for the position. Thank you so much for considering this; I truly "
            f"appreciate your time and any help you are able to offer. Please let "
            f"me know if there is anything else you need from me to proceed."
        ),
        "alumni_outreach": (
            f"I am reaching out as a fellow alum and noticed that you work at "
            f"{company}. I am very interested in the {title} space and would "
            f"value the chance to learn from your experience. My own work is "
            f"focused on {strength}, including projects such as {p1} and {p2} "
            f"that I designed and shipped end to end. Because we share an alma "
            f"mater, I thought you might be willing to share a few minutes of "
            f"perspective on your path and on {company}. I am not expecting "
            f"anything beyond a short conversation, and I am happy to fit around "
            f"your schedule entirely. Hearing how you navigated your career and "
            f"what you enjoy about your team would be genuinely helpful as I plan "
            f"my own next steps. If a brief call or exchange of messages works "
            f"for you, I would be grateful. Thank you for taking the time to read "
            f"this, and thank you in advance for any guidance you can offer. I "
            f"look forward to the possibility of connecting and learning more "
            f"about your experience."
        ),
        "hiring_manager_outreach": (
            f"I am writing to express my strong interest in the {title} role on "
            f"your team at {company}. I wanted to reach out directly because the "
            f"responsibilities described align closely with how I already work. "
            f"My background centers on {strength}, and projects such as {p1} and "
            f"{p2} reflect how I take ownership of complex problems and deliver "
            f"dependable, well-documented results. I have attached my resume so "
            f"you can review the specifics of my experience. I would welcome the "
            f"opportunity to learn more about your team's priorities and to "
            f"explain how my background could support your goals. I recognize "
            f"your time is limited, so I am glad to keep any conversation brief "
            f"and focused on what matters most to you. If it would be helpful, I "
            f"can share additional context on the projects most relevant to this "
            f"position. Thank you for considering my note; I appreciate your "
            f"attention and would be glad to connect whenever it is convenient "
            f"for you. I look forward to the chance to discuss the role further."
        ),
        "interview_thank_you": (
            f"Thank you for taking the time to speak with me about the {title} "
            f"role at {company} on [Date]. I really enjoyed our conversation and "
            f"appreciated learning more about your team and its priorities. Our "
            f"discussion reinforced my enthusiasm for the position and for the "
            f"work your team is doing. My background centers on {strength}, and "
            f"projects such as {p1} and {p2} reflect the kind of grounded, "
            f"reliable delivery I would bring to this role. I was especially glad "
            f"to discuss how my experience maps to the responsibilities we "
            f"covered, and I left the conversation even more excited about the "
            f"opportunity. If there is any additional information I can provide "
            f"to support your decision, please do not hesitate to ask; I am happy "
            f"to follow up promptly. Thank you again for your time, your "
            f"thoughtful questions, and the chance to learn more about {company}. "
            f"I look forward to hearing about the next steps and hope to have the "
            f"opportunity to contribute to your team."
        ),
        "application_status_follow_up": (
            f"I am writing to check on the status of my application for the "
            f"{title} role at {company}, which I submitted on [Date]. I remain "
            f"very interested in the opportunity and wanted to confirm that my "
            f"materials were received. My background is focused on {strength}, "
            f"and projects such as {p1} and {p2} demonstrate how I deliver "
            f"reliable, well-documented outcomes from start to finish. I "
            f"understand that reviewing applications takes time, and I appreciate "
            f"the care your team puts into the process. If there is any "
            f"additional information, references, or materials that would help "
            f"your evaluation, I would be glad to provide them right away. My "
            f"resume is attached again so that everything is easy to find in one "
            f"place. I would welcome any update you are able to share regarding "
            f"the timeline or next steps. Thank you very much for your time and "
            f"consideration; I look forward to hearing from you and to the "
            f"possibility of contributing to your team at {company}."
        ),
    }


def _learning_bodies(
    *,
    company: str,
    title: str,
    candidate: str,
    projects: list[str],
    strength: str,
) -> dict[str, str]:
    p1 = projects[0] if projects else "my current project"
    p2 = projects[1] if len(projects) > 1 else p1
    return {
        "networking": (
            f"I am working to grow my skills toward the {title} space and came "
            f"across {company} while researching teams I admire. I am reaching "
            f"out purely to learn, not to apply, because I want to understand the "
            f"field more deeply before pursuing roles like this. My current work "
            f"focuses on {strength}, including projects such as {p1} and {p2} "
            f"that I am building to strengthen my foundation. I would value your "
            f"perspective on which skills matter most and how you developed them "
            f"over time. If you have ten or fifteen minutes in the coming weeks, "
            f"I would be grateful for a brief conversation about your path and "
            f"what you have learned. I am happy to work entirely around your "
            f"schedule and to keep the discussion short and focused on learning. "
            f"Thank you for considering my request; even a few pointers would "
            f"mean a great deal as I continue to develop. I look forward to the "
            f"possibility of connecting and learning from your experience in the "
            f"field over the months ahead."
        ),
        "alumni_outreach": (
            f"I am reaching out as a fellow alum who noticed you work at "
            f"{company}. I am currently focused on building my skills toward the "
            f"{title} space and am contacting you to learn, not to apply. My work "
            f"right now centers on {strength}, including projects such as {p1} "
            f"and {p2} that I am developing to close gaps in my foundation. "
            f"Because we share an alma mater, I hoped you might share a few "
            f"minutes of perspective on the skills that matter most and how you "
            f"grew into your role. I am not expecting anything beyond a short "
            f"conversation, and I am glad to fit entirely around your schedule. "
            f"Hearing how you navigated your early career and what you would "
            f"prioritize learning would be genuinely helpful as I plan my next "
            f"steps. If a brief call or exchange of messages works for you, I "
            f"would be grateful. Thank you for taking the time to read this, and "
            f"thank you in advance for any guidance you can offer as I continue "
            f"to learn and grow."
        ),
    }


def generate_emails(
    request: StrategyGenerationRequest,
    email_types: list[str] | None = None,
) -> EmailGenerationResponse:
    requested = list(email_types) if email_types else list(EMAIL_TYPES)

    company = (request.job_description.company_name or "").strip()
    title = (request.job_description.job_title or "").strip()
    if not company or not title:
        return EmailGenerationResponse(
            blocked=True,
            reason="Job description must include company name and job title.",
        )

    if request.resume_content is None:
        return EmailGenerationResponse(
            blocked=True,
            reason="Resume content is required to generate grounded emails.",
        )

    projects = [item.name for item in request.resume_content.projects]
    candidate = request.resume_content.header.full_name
    strength = _strength_phrase(request.fit_report.strengths)
    low_fit = request.fit_report.overall_score < 60.0

    supported_metrics = list(request.profile.metrics)
    for project in request.projects:
        supported_metrics.extend(project.metrics)
    for role in request.experience:
        supported_metrics.extend(role.metrics)

    standard_bodies = _bodies(
        company=company,
        title=title,
        candidate=candidate,
        projects=projects,
        strength=strength,
        low_fit=low_fit,
    )
    learning_bodies = _learning_bodies(
        company=company,
        title=title,
        candidate=candidate,
        projects=projects,
        strength=strength,
    )

    greetings = {
        "application_submission": "Dear [Hiring Manager Name],",
        "recruiter_follow_up": "Dear [Recruiter Name],",
        "networking": "Dear [Contact Name],",
        "referral_request": "Dear [Contact Name],",
        "alumni_outreach": "Dear [Alumni Name],",
        "hiring_manager_outreach": "Dear [Hiring Manager Name],",
        "interview_thank_you": "Dear [Interviewer Name],",
        "application_status_follow_up": "Dear [Recruiter Name],",
    }
    placeholder_map = {
        "application_submission": ["[Hiring Manager Name]", "[Your Phone Number]", "[Your Name]"],
        "recruiter_follow_up": ["[Recruiter Name]", "[Date]", "[Your Name]"],
        "networking": ["[Contact Name]", "[Your Name]"],
        "referral_request": ["[Contact Name]", "[Your Name]"],
        "alumni_outreach": ["[Alumni Name]", "[Your Name]"],
        "hiring_manager_outreach": ["[Hiring Manager Name]", "[Your Name]"],
        "interview_thank_you": ["[Interviewer Name]", "[Date]", "[Your Name]"],
        "application_status_follow_up": ["[Recruiter Name]", "[Date]", "[Your Name]"],
    }
    subjects = {
        "application_submission": f"Application: {title} at {company}",
        "recruiter_follow_up": f"Following up: {title} at {company}",
        "networking": f"Learning about {title} work at {company}",
        "referral_request": f"Referral request: {title} at {company}",
        "alumni_outreach": f"Fellow alum interested in {company}",
        "hiring_manager_outreach": f"Interest in {title} at {company}",
        "interview_thank_you": f"Thank you: {title} interview",
        "application_status_follow_up": f"Status check: {title} at {company}",
    }
    fallback_subjects = {
        "application_submission": "Job application",
        "recruiter_follow_up": "Application follow-up",
        "networking": "Networking request",
        "referral_request": "Referral request",
        "alumni_outreach": "Fellow alum reaching out",
        "hiring_manager_outreach": "Role interest",
        "interview_thank_you": "Thank you",
        "application_status_follow_up": "Application status check",
    }
    closing = "Best regards,\n[Your Name]"

    emails: list[EmailContent] = []
    blocked_types: list[str] = []
    warnings: list[str] = []

    for email_type in requested:
        if email_type not in EMAIL_TYPES:
            warnings.append(f"Unknown email type ignored: {email_type}")
            continue

        if low_fit and email_type not in LOW_FIT_ALLOWED_EMAIL_TYPES:
            blocked_types.append(email_type)
            continue

        if low_fit:
            body = learning_bodies[email_type]
        else:
            body = standard_bodies[email_type]

        email = _build_email(
            email_type=email_type,
            subject=subjects[email_type],
            fallback_subject=fallback_subjects[email_type],
            greeting=greetings[email_type],
            body=body,
            closing=closing,
            placeholders=placeholder_map[email_type],
            company=company,
            title=title,
            projects=projects,
            request=request,
            supported_metrics=supported_metrics,
        )
        emails.append(email)
        warnings.extend(email.validation_result.warnings)

    if low_fit:
        warnings.append(
            "Fit score is below 60. Apply-oriented emails are blocked; only "
            "learning and networking outreach is generated."
        )

    return EmailGenerationResponse(
        blocked=False,
        reason=None,
        emails=emails,
        blocked_email_types=blocked_types,
        warnings=warnings,
    )
