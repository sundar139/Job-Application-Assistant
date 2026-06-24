import json
from pathlib import Path

from app.db import models

DASHBOARD_FIXTURES = (
    Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "dashboard"
)
RESUME_FIXTURES = Path(__file__).resolve().parents[3] / "data" / "eval" / "fixtures" / "resume"


def _create_chat(client) -> str:
    response = client.post(
        "/api/chats",
        json={"company_name": "Pond & Company", "job_title": "AI Engineer"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def _seed_metrics(db_session, chat_id: str) -> None:
    rows = json.loads((DASHBOARD_FIXTURES / "sample_metrics.json").read_text("utf-8"))
    for row in rows:
        db_session.add(
            models.EvaluationMetricRecord(
                chat_id=chat_id,
                stage=row["stage"],
                metric_name=row["metric_name"],
                metric_value=row.get("metric_value"),
                metric_unit=row["metric_unit"],
                status=row["status"],
                duration_ms=row.get("duration_ms"),
                warning_count=row.get("warning_count", 0),
            )
        )
    db_session.commit()


def _seed_resume(db_session, chat_id: str) -> str:
    raw = json.loads((RESUME_FIXTURES / "sample_resume_with_fake_github.json").read_text("utf-8"))
    raw["projects"][0]["github_url"] = "https://github.com/example/claims-triage-copilot"
    record = models.ResumeContentRecord(
        chat_id=chat_id, payload_json=json.dumps(raw), validation_status="valid"
    )
    db_session.add(record)
    db_session.commit()
    db_session.refresh(record)
    return record.id


def test_dashboard_summary_includes_all_metrics(client, db_session) -> None:
    chat_id = _create_chat(client)
    _seed_metrics(db_session, chat_id)
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 200
    body = response.json()
    assert len(body["quality_metrics"]) >= 0
    quality = body["quality_metrics"]
    names = set(quality.keys())
    assert "resume_compile_success_rate" in names
    # Displayed value matches the database fixture (1 success of 2 attempts).
    assert quality["resume_compile_success_rate"]["value"] == 50.0


def test_dashboard_quality_endpoint(client, db_session) -> None:
    chat_id = _create_chat(client)
    _seed_metrics(db_session, chat_id)
    response = client.get("/api/dashboard/quality")
    assert response.status_code == 200
    body = response.json()
    assert body["jd_parsing_accuracy"]["value"] is not None


def test_empty_db_returns_warnings_not_zeros(client) -> None:
    response = client.get("/api/dashboard/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["warnings"]
    assert body["quality_metrics"]["jd_parsing_accuracy"]["value"] is None
    assert body["quality_metrics"]["jd_parsing_accuracy"]["available"] is False


def test_chat_claim_risks_and_global_listing(client, db_session) -> None:
    chat_id = _create_chat(client)
    _seed_resume(db_session, chat_id)
    chat_risks = client.get(f"/api/chats/{chat_id}/claim-risks")
    assert chat_risks.status_code == 200
    assert isinstance(chat_risks.json(), list)
    assert chat_risks.json()  # resume bullets produce claim risk rows

    global_risks = client.get("/api/dashboard/claim-risks")
    assert global_risks.status_code == 200
    assert len(global_risks.json()) == len(chat_risks.json())


def test_chat_evidence_traces_field_level(client, db_session) -> None:
    chat_id = _create_chat(client)
    _seed_resume(db_session, chat_id)
    traces = client.get(f"/api/chats/{chat_id}/evidence-traces")
    assert traces.status_code == 200
    assert traces.json()
    one = client.get(
        f"/api/chats/{chat_id}/evidence-traces",
        params={"field_path": "projects[0].bullets[0]"},
    )
    assert one.status_code == 200
    assert all(item["field_path"] == "projects[0].bullets[0]" for item in one.json())


def test_artifact_evidence_traces(client, db_session) -> None:
    chat_id = _create_chat(client)
    artifact_id = _seed_resume(db_session, chat_id)
    response = client.get(f"/api/artifacts/{artifact_id}/evidence-traces")
    assert response.status_code == 200
    assert response.json()
    missing = client.get("/api/artifacts/does-not-exist/evidence-traces")
    assert missing.status_code == 404


def test_regression_log_endpoint(client) -> None:
    response = client.get("/api/dashboard/regression-log")
    assert response.status_code == 200
    body = response.json()
    assert body["total_entries"] >= 1
    assert body["complete_entries"] >= 1


def test_invalid_chat_claim_risks_returns_404(client) -> None:
    response = client.get("/api/chats/00000000-0000-0000-0000-000000000000/claim-risks")
    assert response.status_code == 404
