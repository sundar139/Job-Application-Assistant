from datetime import UTC, datetime

from app.models.networking import (
    FollowUpStep,
    NetworkingGenerationRequest,
    NetworkingMessageTemplate,
    NetworkingStrategy,
)
from app.services.networking.linkedin_query_generator import generate_linkedin_queries

WHO_TO_SEARCH_FOR = [
    "Recruiter at the company",
    "Talent acquisition partner",
    "Hiring manager for the target department",
    "Team lead on the relevant team",
    "Employees in the target department",
    "Alumni from your school at the company",
    "People in similar roles at the company",
]

PRIORITY_ORDER = [
    "recruiter",
    "talent_acquisition",
    "hiring_manager",
    "alumni",
    "role_peers",
]

CONTACT_TRACKING_CHECKLIST = [
    "Record each contact you find with their role and source query.",
    "Mark status as found, then contacted once you reach out.",
    "Set a next follow-up date for every active contact.",
    "Update status to replied or closed as the conversation progresses.",
]

MANUAL_ONLY_WARNINGS = [
    "These are manual search queries only. Paste them into a search engine yourself.",
    "Do not scrape, automate, or use bots against LinkedIn.",
    "Never invent recruiter names, hiring managers, alumni, or referrals.",
]


def _message_templates(company: str, title: str) -> list[NetworkingMessageTemplate]:
    return [
        NetworkingMessageTemplate(
            template_type="connection_request",
            subject=None,
            body=(
                f"Hi [Contact Name], I came across your profile while researching the "
                f"{title} space at {company}. I would value connecting and learning from "
                f"your experience. Thank you for considering my request."
            ),
        ),
        NetworkingMessageTemplate(
            template_type="recruiter_intro",
            subject=f"Interest in {title} at {company}",
            body=(
                f"Hi [Recruiter Name], I am very interested in the {title} role at "
                f"{company}. I would appreciate the chance to share how my background "
                f"aligns. Could we connect briefly? Thank you for your time."
            ),
        ),
        NetworkingMessageTemplate(
            template_type="referral_request",
            subject=None,
            body=(
                f"Hi [Contact Name], I am applying for the {title} role at {company} and "
                f"wondered whether you might be open to referring me. No pressure at all, "
                f"and I am happy to share more details. Thank you for considering it."
            ),
        ),
    ]


def _follow_up_timeline() -> list[FollowUpStep]:
    return [
        FollowUpStep(timing="Day 0", action="Send the initial connection or outreach message."),
        FollowUpStep(timing="Day 3", action="Send one gentle follow-up if there is no reply."),
        FollowUpStep(timing="Day 7", action="Send a final brief follow-up, then pause outreach."),
        FollowUpStep(timing="Day 14", action="Mark the contact as closed if there is no response."),
    ]


def generate_networking_strategy(
    request: NetworkingGenerationRequest,
) -> NetworkingStrategy:
    company = request.company_name.strip()
    title = request.job_title.strip()
    queries = generate_linkedin_queries(
        company_name=company,
        job_title=title,
        role_keywords=request.role_keywords,
        has_ksu_education=request.has_ksu_education,
    )

    return NetworkingStrategy(
        company_name=company,
        job_title=title,
        who_to_search_for=list(WHO_TO_SEARCH_FOR),
        search_queries=queries,
        priority_order=list(PRIORITY_ORDER),
        message_templates=_message_templates(company, title),
        follow_up_timeline=_follow_up_timeline(),
        contact_tracking_checklist=list(CONTACT_TRACKING_CHECKLIST),
        warnings=list(MANUAL_ONLY_WARNINGS),
        chat_id=request.chat_id,
        generated_at=datetime.now(UTC),
    )
