import json
from pathlib import Path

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
