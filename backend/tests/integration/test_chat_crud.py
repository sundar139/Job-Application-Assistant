def test_chat_create_get_delete(client):
    create_resp = client.post(
        "/api/chats",
        json={"company_name": "Acme", "job_title": "Backend Engineer", "notes": "Priority role"},
    )
    assert create_resp.status_code == 201
    chat = create_resp.json()
    chat_id = chat["id"]

    get_resp = client.get(f"/api/chats/{chat_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["company_name"] == "Acme"

    delete_resp = client.delete(f"/api/chats/{chat_id}")
    assert delete_resp.status_code == 204

    missing_resp = client.get(f"/api/chats/{chat_id}")
    assert missing_resp.status_code == 404


def test_messages_create_and_list(client):
    create_chat = client.post("/api/chats", json={"company_name": "Beta"})
    chat_id = create_chat.json()["id"]

    create_message = client.post(
        f"/api/chats/{chat_id}/messages",
        json={"role": "user", "content": "Please evaluate fit."},
    )
    assert create_message.status_code == 201

    list_messages = client.get(f"/api/chats/{chat_id}/messages")
    assert list_messages.status_code == 200
    messages = list_messages.json()
    assert len(messages) == 1
    assert messages[0]["content"] == "Please evaluate fit."
