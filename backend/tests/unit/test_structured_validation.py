import json
from pathlib import Path

from app.services.extraction.evidence import (
    build_evidence_item,
    extract_bullets,
    extract_catalog_terms,
    extract_emails_and_links,
    extract_github_urls,
    normalize_whitespace,
    preserve_date_spans,
    split_sections,
)
from app.services.extraction.schema_exporter import export_structured_schemas


def test_exported_schemas_are_valid_json_and_have_expected_fields() -> None:
    exported = export_structured_schemas()

    required_files = {
        "jd.schema.json",
        "profile.schema.json",
        "project.schema.json",
        "experience.schema.json",
        "structured_extraction.schema.json",
    }
    assert required_files.issubset(exported.keys())

    for schema_path in exported.values():
        assert schema_path.exists()
        parsed = json.loads(schema_path.read_text(encoding="utf-8"))
        assert isinstance(parsed, dict)
        assert "type" in parsed

    jd_schema = json.loads(exported["jd.schema.json"].read_text(encoding="utf-8"))
    assert "company_name" in jd_schema["properties"]
    assert "job_title" in jd_schema["properties"]
    assert "required_skills" in jd_schema["properties"]
    assert "evidence" in jd_schema["properties"]

    profile_schema = json.loads(exported["profile.schema.json"].read_text(encoding="utf-8"))
    assert "contact" in profile_schema["properties"]
    assert "experience_roles" in profile_schema["properties"]
    assert "certifications" in profile_schema["properties"]

    project_schema = json.loads(exported["project.schema.json"].read_text(encoding="utf-8"))
    assert "name" in project_schema["properties"]
    assert "github_url" in project_schema["properties"]
    assert "evidence" in project_schema["properties"]

    experience_schema = json.loads(exported["experience.schema.json"].read_text(encoding="utf-8"))
    assert "title" in experience_schema["properties"]
    assert "company" in experience_schema["properties"]
    assert "bullets" in experience_schema["properties"]

    structured_schema = json.loads(
        exported["structured_extraction.schema.json"].read_text(encoding="utf-8")
    )
    assert "job_description" in structured_schema["properties"]
    assert "profile" in structured_schema["properties"]
    assert "projects" in structured_schema["properties"]
    assert "experience" in structured_schema["properties"]


def test_schema_files_are_written_to_repo_root_schemas_dir() -> None:
    exported = export_structured_schemas()
    for schema_path in exported.values():
        parts = Path(schema_path).parts
        assert "schemas" in parts


def test_evidence_helpers_preserve_literal_values() -> None:
    text = """## Experience
Senior Data Engineer at Meridian Labs
- Built RAG workflows for enterprise assistants.
Dates: Jan 2021 - Present
GitHub: https://github.com/acme/meridian-assistant
Email: alex@example.com
"""

    normalized = normalize_whitespace(text)
    assert "Senior Data Engineer at Meridian Labs" in normalized

    bullets = extract_bullets(text)
    assert bullets == ["Built RAG workflows for enterprise assistants."]

    sections = split_sections(text)
    assert "experience" in sections

    github_urls = extract_github_urls(text)
    assert github_urls == ["https://github.com/acme/meridian-assistant"]

    emails, links = extract_emails_and_links(text)
    assert emails == ["alex@example.com"]
    assert "https://github.com/acme/meridian-assistant" in links

    dates = preserve_date_spans(text)
    assert "Jan 2021 - Present" in dates

    catalog_terms = extract_catalog_terms(text, ["RAG", "Python"])
    assert catalog_terms == ["RAG"]


def test_build_evidence_item_finds_literal_source_offsets() -> None:
    source = "Company: Pond & Company\nRole: AI Engineer\nLocation: Georgia\n"
    evidence = build_evidence_item(source, "company_name", "Pond & Company")

    assert evidence.field_name == "company_name"
    assert evidence.extracted_value == "Pond & Company"
    assert evidence.evidence_text == "Company: Pond & Company"
    assert evidence.character_start is not None
    assert evidence.character_end is not None
