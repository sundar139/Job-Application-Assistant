def _create_chat(client) -> str:
    response = client.post(
        "/api/chats",
        json={"company_name": "Pond & Company", "job_title": "AI Engineer"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_log_and_list_metric_by_chat(client) -> None:
    chat_id = _create_chat(client)
    log = client.post(
        "/api/metrics",
        json={
            "stage": "resume_generation",
            "metric_name": "resume_generation",
            "metric_unit": "bool",
            "metric_value": 1.0,
            "status": "success",
            "chat_id": chat_id,
        },
    )
    assert log.status_code == 200
    assert log.json()["chat_id"] == chat_id
    assert log.json()["created_at"] is not None

    listing = client.get(f"/api/chats/{chat_id}/metrics")
    assert listing.status_code == 200
    assert len(listing.json()) == 1
    assert listing.json()[0]["metric_name"] == "resume_generation"


def test_metrics_summary_endpoint(client) -> None:
    chat_id = _create_chat(client)
    for status_value in ("success", "success", "failed"):
        client.post(
            "/api/metrics",
            json={
                "stage": "latex_rendering",
                "metric_name": "resume_compile",
                "metric_unit": "bool",
                "metric_value": 1.0 if status_value == "success" else 0.0,
                "status": status_value,
                "chat_id": chat_id,
            },
        )
    summary = client.get("/api/metrics/summary")
    assert summary.status_code == 200
    resume_compile = next(
        item for item in summary.json() if item["metric_name"] == "resume_compile"
    )
    assert resume_compile["count"] == 3
    assert resume_compile["success_count"] == 2
    assert resume_compile["failed_count"] == 1


def test_metrics_for_missing_chat_returns_404(client) -> None:
    response = client.get("/api/chats/00000000-0000-0000-0000-000000000000/metrics")
    assert response.status_code == 404
