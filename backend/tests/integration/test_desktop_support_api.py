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
