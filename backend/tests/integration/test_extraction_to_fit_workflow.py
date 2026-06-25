"""Regression guard: the extraction output must feed fit-analysis directly.

The desktop client posts the structured-extraction result straight to
``/chats/{id}/fit-analysis`` (see ``useWorkflow`` in the renderer). The fit
scorer previously passed ``ExperienceRoleExtraction.evidence`` (a list of
``EvidenceItem``) into ``MatchedItem.evidence`` (a list of ``MatchEvidence``),
which raised a 500 on any real extraction output that carried evidence. The
existing fit tests used curated fixtures whose experience evidence was empty,
so the mismatch was never exercised. This test runs the real upload ->
extraction -> fit chain end to end.
"""

from pathlib import Path

FIXTURES_ROOT = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures"


def _create_chat(client) -> str:
    response = client.post("/api/chats", json={"company_name": "Pond & Company"})
    assert response.status_code == 201
    return response.json()["id"]


def _upload(client, chat_id: str, fixture_name: str, kind: str) -> str:
    path = FIXTURES_ROOT / fixture_name
    with path.open("rb") as fh:
        response = client.post(
            f"/api/chats/{chat_id}/documents",
            files={"file": (fixture_name, fh, "text/markdown")},
            data={"document_kind": kind},
        )
    assert response.status_code == 201
    return response.json()["id"]


def test_extraction_output_feeds_fit_analysis(client):
    chat_id = _create_chat(client)
    docs = {
        "job_description": _upload(client, chat_id, "sample_pond_company_jd.md", "job_description"),
        "resume": _upload(client, chat_id, "sample_resume_profile.md", "resume"),
        "projects": _upload(client, chat_id, "sample_projects.md", "projects"),
        "experience": _upload(client, chat_id, "sample_experience.md", "experience"),
    }

    extraction = client.post(
        f"/api/chats/{chat_id}/extraction/run",
        json={
            "job_description_document_id": docs["job_description"],
            "resume_document_id": docs["resume"],
            "projects_document_id": docs["projects"],
            "experience_document_id": docs["experience"],
        },
    )
    assert extraction.status_code == 200
    ext = extraction.json()
    # The real extraction populates experience evidence; that is what tripped the bug.
    assert any(role.get("evidence") for role in ext["experience"])

    fit = client.post(
        f"/api/chats/{chat_id}/fit-analysis",
        json={
            "job_description": ext["job_description"],
            "profile": ext["profile"],
            "projects": ext["projects"],
            "experience": ext["experience"],
        },
    )
    assert fit.status_code == 200, fit.text
    report = fit.json()["report"]
    assert report["overall_score"] >= 0.0

    experience_dimension = next(
        d for d in report["dimension_scores"]
        if d["name"] == "Experience and seniority alignment"
    )
    # Evidence must have been converted into MatchEvidence (field_name/source_value).
    for matched in experience_dimension["matched_items"]:
        for evidence in matched["evidence"]:
            assert evidence["field_name"]
            assert evidence["source_value"]
