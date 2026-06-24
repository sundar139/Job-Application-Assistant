"""Generate manual, copy-and-paste Google-style LinkedIn search strings.

This module produces plain search strings only. It never performs any network
request, browser automation, scraping, or API call. All output is intended to be
pasted manually into a search engine by the user.
"""

from app.models.networking import LinkedinQuery

KSU_NAME = "Kennesaw State University"


def _quote(value: str) -> str:
    return '"' + value.replace('"', "").strip() + '"'


def _department_from(role_keywords: list[str], job_title: str) -> str:
    for keyword in role_keywords:
        if keyword.strip():
            return keyword.strip()
    return (job_title or "Engineering").strip()


def generate_linkedin_queries(
    *,
    company_name: str,
    job_title: str,
    role_keywords: list[str] | None = None,
    has_ksu_education: bool = False,
) -> list[LinkedinQuery]:
    company = (company_name or "").strip()
    title = (job_title or "").strip()
    keywords = [item.strip() for item in (role_keywords or []) if item.strip()]
    department = _department_from(keywords, title)

    company_q = _quote(company)
    title_q = _quote(title) if title else _quote("Engineer")

    queries: list[LinkedinQuery] = [
        LinkedinQuery(
            query=f'site:linkedin.com/in {company_q} "Recruiter" {title_q}',
            category="recruiter",
            rationale="Find recruiters at the company hiring for this role.",
        ),
        LinkedinQuery(
            query=f'site:linkedin.com/in {company_q} "Talent Acquisition"',
            category="talent_acquisition",
            rationale="Find talent acquisition partners who manage the pipeline.",
        ),
        LinkedinQuery(
            query=f'site:linkedin.com/in {company_q} "Hiring Manager" {_quote(department)}',
            category="hiring_manager",
            rationale="Find the likely hiring manager for the target department.",
        ),
        LinkedinQuery(
            query=f"site:linkedin.com/in {company_q} {title_q}",
            category="role_peers",
            rationale="Find people already doing this role to learn and connect.",
        ),
    ]

    for keyword in keywords[:3]:
        queries.append(
            LinkedinQuery(
                query=f"site:linkedin.com/in {company_q} {_quote(keyword)}",
                category="role_peers",
                rationale=f"Find employees with {keyword} experience at the company.",
            )
        )

    if has_ksu_education:
        queries.append(
            LinkedinQuery(
                query=f"site:linkedin.com/in {company_q} {_quote(KSU_NAME)}",
                category="alumni",
                rationale="Find alumni from Kennesaw State University at the company.",
            )
        )

    return queries
