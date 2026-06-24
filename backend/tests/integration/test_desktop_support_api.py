def test_patch_chat_updates_company_title_notes_status(client):
    create_resp = client.post("/api/chats", json={"company_name": "Acme"})
    assert create_resp.status_code == 201
    chat_id = create_resp.json()["id"]

    patch_resp = client.patch(
        f"/api/chats/{chat_id}",
        json={
            "company_name": "Pond",
            "job_title": "AI Engineer",
            "notes": "Strong match",
            "status": "scored",
        },
    )
    assert patch_resp.status_code == 200
    body = patch_resp.json()
    assert body["company_name"] == "Pond"
    assert body["job_title"] == "AI Engineer"
    assert body["notes"] == "Strong match"
    assert body["status"] == "scored"


def test_patch_chat_partial_update_leaves_other_fields(client):
    create_resp = client.post(
        "/api/chats",
        json={"company_name": "Acme", "job_title": "Backend Engineer"},
    )
    chat_id = create_resp.json()["id"]

    patch_resp = client.patch(f"/api/chats/{chat_id}", json={"notes": "Follow up"})
    assert patch_resp.status_code == 200
    body = patch_resp.json()
    assert body["company_name"] == "Acme"
    assert body["job_title"] == "Backend Engineer"
    assert body["notes"] == "Follow up"


def test_patch_missing_chat_returns_404(client):
    resp = client.patch("/api/chats/does-not-exist", json={"notes": "x"})
    assert resp.status_code == 404


def test_settings_defaults_and_persistence(client):
    get_resp = client.get("/api/settings")
    assert get_resp.status_code == 200
    defaults = get_resp.json()
    assert defaults["model"]["jd_parser_model"] == "qwen3:8b"
    assert defaults["model"]["fit_scorer_model"] == "deepseek-r1:8b"
    assert defaults["pdf"]["enforce_one_page"] is True

    defaults["saved_memories"]["preferred_resume_style"] = "concise"
    defaults["pdf"]["enforce_one_page"] = False
    defaults["model"]["resume_generator_model"] = "qwen3:14b"
    put_resp = client.put("/api/settings", json=defaults)
    assert put_resp.status_code == 200

    reload_resp = client.get("/api/settings")
    body = reload_resp.json()
    assert body["saved_memories"]["preferred_resume_style"] == "concise"
    assert body["pdf"]["enforce_one_page"] is False
    assert body["model"]["resume_generator_model"] == "qwen3:14b"


def test_memories_notes_references_crud(client):
    memory = client.post("/api/memories", json={"key": "tone", "value": "direct"})
    assert memory.status_code == 201
    memory_id = memory.json()["id"]
    assert any(item["key"] == "tone" for item in client.get("/api/memories").json())
    assert client.delete(f"/api/memories/{memory_id}").status_code == 204
    assert client.delete(f"/api/memories/{memory_id}").status_code == 404

    note = client.post("/api/notes", json={"content": "Mention distributed systems"})
    assert note.status_code == 201
    note_id = note.json()["id"]
    assert len(client.get("/api/notes").json()) == 1
    assert client.delete(f"/api/notes/{note_id}").status_code == 204

    reference = client.post(
        "/api/references",
        json={"source_type": "github", "source_value": "https://github.com/example"},
    )
    assert reference.status_code == 201
    assert client.get("/api/references").json()[0]["source_type"] == "github"


def test_artifact_download_rejects_invalid_id(client):
    resp = client.get("/api/artifacts/not-a-real-artifact/download")
    assert resp.status_code == 404
