from app.models.strategy import InterviewPrep, StrategyGenerationRequest


def _selected_projects(request: StrategyGenerationRequest) -> list[str]:
    if request.resume_content is not None and request.resume_content.projects:
        return [item.name for item in request.resume_content.projects]
    if request.fit_report.top_project_candidates:
        return [item.project_name for item in request.fit_report.top_project_candidates]
    return [item.name for item in request.profile.projects[:4]]


def generate_interview_prep(request: StrategyGenerationRequest) -> InterviewPrep:
    jd = request.job_description
    company = (jd.company_name or "the company").strip()
    title = (jd.job_title or "the role").strip()
    projects = _selected_projects(request)
    responsibilities = [item for item in jd.responsibilities if item.strip()]
    required_skills = [item for item in jd.required_skills if item.strip()]
    gaps = [item for item in request.fit_report.critical_gaps if item.strip()]
    experience_titles = [role.title for role in request.experience]

    likely_screening_questions = [
        f"Walk me through your background and why you are interested in {title}.",
        f"What do you know about {company} and this role?",
        "What are your salary expectations and availability?",
    ]

    technical_questions = [
        f"How would you approach: {item}?" for item in responsibilities[:3]
    ]
    technical_questions.extend(
        f"Describe your hands-on experience with {skill}." for skill in required_skills[:3]
    )
    if not technical_questions:
        technical_questions = [
            f"Describe the technical skills most relevant to {title}.",
        ]

    behavioral_questions = [
        "Tell me about a time you delivered under a tight deadline.",
        "Describe a conflict with a stakeholder and how you resolved it.",
        "Give an example of a project that did not go as planned and what you learned.",
    ]

    project_deep_dive_questions = [
        f"Walk me through {name}: your role, the architecture, and the outcome."
        for name in projects
    ]

    company_role_questions = [
        f"How does this {title} role contribute to {company}'s goals?",
    ]
    if responsibilities:
        company_role_questions.append(
            f"Which responsibility matters most for success: {responsibilities[0]}?"
        )

    answer_talking_points = [
        f"Anchor answers in the selected projects: {', '.join(projects)}.",
        "Use specific, verifiable outcomes from your supported experience.",
    ]
    if experience_titles:
        answer_talking_points.append(
            f"Reference your experience as {' and '.join(experience_titles[:2])}."
        )

    if gaps:
        risk_questions = [
            f"How would you handle a requirement around {item}?" for item in gaps
        ]
    else:
        risk_questions = [
            "Where do you see the steepest learning curve in this role, and how would "
            "you close it quickly?"
        ]

    questions_to_ask_interviewer = [
        "What does success look like in the first ninety days?",
        "How is the team structured and how is work prioritized?",
        f"What are the biggest challenges facing the {title} role right now?",
    ]

    preparation_checklist = [
        f"Review the {company} job description and responsibilities.",
        "Prepare a two-minute walkthrough for each selected project.",
        "Prepare STAR-format stories for the behavioral questions.",
        "Prepare questions to ask the interviewer.",
    ]
    if gaps:
        preparation_checklist.append(
            "Prepare honest, plan-oriented answers for each critical gap."
        )

    return InterviewPrep(
        likely_screening_questions=likely_screening_questions,
        technical_questions=technical_questions,
        behavioral_questions=behavioral_questions,
        project_deep_dive_questions=project_deep_dive_questions,
        company_role_questions=company_role_questions,
        answer_talking_points=answer_talking_points,
        risk_questions=risk_questions,
        questions_to_ask_interviewer=questions_to_ask_interviewer,
        preparation_checklist=preparation_checklist,
    )
