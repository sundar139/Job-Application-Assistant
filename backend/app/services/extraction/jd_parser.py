import re

from app.models.jd import JDExtraction
from app.services.extraction.evidence import (
    build_evidence_item,
    extract_bullets,
    extract_catalog_terms,
)

KNOWN_SKILLS = [
    "Python",
    "RAG",
    "LLM APIs",
    "Enterprise Applications",
    "LangChain",
    "Vector Databases",
    "Cloud Deployment",
]


def _match_labeled_value(text: str, label: str) -> str | None:
    pattern = re.compile(rf"^\s*{re.escape(label)}\s*:\s*(.+)$", re.IGNORECASE | re.MULTILINE)
    match = pattern.search(text)
    return match.group(1).strip() if match else None


def _split_csv_values(value: str | None) -> list[str]:
    if not value:
        return []
    parts = [item.strip() for item in value.split(",")]
    return [part for part in parts if part]


def _extract_salary(text: str) -> str | None:
    labeled_salary = _match_labeled_value(text, "Salary")
    if labeled_salary:
        return labeled_salary

    pattern = re.compile(r"\$\d[\d,]*(?:\s*[-–to]+\s*\$\d[\d,]*)?")
    match = pattern.search(text)
    if match:
        return match.group(0)

    return None


def _collect_evidence(text: str, payload: JDExtraction) -> list:
    evidence = []
    scalar_fields = [
        "company_name",
        "job_title",
        "location",
        "work_mode",
        "salary_range",
        "employment_type",
        "seniority_level",
        "years_of_experience",
        "work_authorization_constraints",
        "travel_requirements",
    ]
    for field_name in scalar_fields:
        value = getattr(payload, field_name)
        if value:
            evidence.append(build_evidence_item(text, field_name, value))

    list_fields = [
        "required_skills",
        "preferred_skills",
        "required_tools",
        "preferred_tools",
        "degree_requirements",
        "certification_requirements",
        "domain_requirements",
        "responsibilities",
        "soft_skills",
        "leadership_requirements",
        "ats_keywords",
    ]
    for field_name in list_fields:
        values = getattr(payload, field_name)
        for item in values:
            evidence.append(build_evidence_item(text, field_name, item))

    return evidence


def parse_jd_text(text: str) -> JDExtraction:
    if not text.strip():
        raise ValueError("Job description input text is empty")

    company_name = _match_labeled_value(text, "Company")
    job_title = _match_labeled_value(text, "Role") or _match_labeled_value(text, "Job Title")
    location = _match_labeled_value(text, "Location")
    work_mode = _match_labeled_value(text, "Work Mode")
    salary_range = _extract_salary(text)
    employment_type = _match_labeled_value(text, "Employment Type")
    seniority_level = _match_labeled_value(text, "Seniority")
    years_of_experience = _match_labeled_value(text, "Years of Experience")

    required_skills = _split_csv_values(_match_labeled_value(text, "Required Skills"))
    preferred_skills = _split_csv_values(_match_labeled_value(text, "Preferred Skills"))
    required_tools = _split_csv_values(_match_labeled_value(text, "Required Tools"))
    preferred_tools = _split_csv_values(_match_labeled_value(text, "Preferred Tools"))
    degree_requirements = _split_csv_values(_match_labeled_value(text, "Degree Requirements"))
    certification_requirements = _split_csv_values(
        _match_labeled_value(text, "Certification Requirements")
    )
    domain_requirements = _split_csv_values(_match_labeled_value(text, "Domain Requirements"))

    responsibilities = []
    responsibilities_match = re.search(
        r"Responsibilities\s*:\s*(.+?)(?:\n\s*ATS Keywords\s*:|\Z)",
        text,
        re.IGNORECASE | re.DOTALL,
    )
    if responsibilities_match:
        responsibilities = extract_bullets(responsibilities_match.group(1))

    ats_keywords = _split_csv_values(_match_labeled_value(text, "ATS Keywords"))
    if not ats_keywords:
        discovered_keywords = extract_catalog_terms(text, ["AI Engineer", "RAG", "LLM", "Python"])
        ats_keywords = list(dict.fromkeys(discovered_keywords))

    jd = JDExtraction(
        company_name=company_name,
        job_title=job_title,
        location=location,
        work_mode=work_mode,
        salary_range=salary_range,
        employment_type=employment_type,
        seniority_level=seniority_level,
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        required_tools=required_tools,
        preferred_tools=preferred_tools,
        degree_requirements=degree_requirements,
        certification_requirements=certification_requirements,
        domain_requirements=domain_requirements,
        years_of_experience=years_of_experience,
        responsibilities=responsibilities,
        work_authorization_constraints=_match_labeled_value(
            text, "Work Authorization Constraints"
        ),
        travel_requirements=_match_labeled_value(text, "Travel Requirements"),
        soft_skills=_split_csv_values(_match_labeled_value(text, "Soft Skills")),
        leadership_requirements=_split_csv_values(
            _match_labeled_value(text, "Leadership Requirements")
        ),
        ats_keywords=ats_keywords,
    )

    if not jd.required_skills:
        jd.required_skills = extract_catalog_terms(text, KNOWN_SKILLS)

    jd.evidence = _collect_evidence(text, jd)
    return jd
