def test_create_agent_and_chat_logs_tool_calls(client, auth, seeded):
    agent = client.post("/api/agents", headers=auth, json={
        "name": "Pipeline Analyst",
        "description": "Analyzes funnel conversion",
        "system_prompt": "You are a pipeline analyst.",
        "tools": ["campaign_data", "lead_data"],
    }).json()
    chat = client.post(f"/api/agents/{agent['id']}/chat", headers=auth,
                       json={"message": "Where are we losing leads?"}).json()
    assert chat["message"]["content"]
    assert chat["message"]["tool_calls"]


def test_growth_cfo_answers_with_real_numbers(client, auth, seeded):
    agents = client.get("/api/agents", headers=auth).json()
    cfo = next(a for a in agents if a["slug"] == "growth-cfo")
    chat = client.post(f"/api/agents/{cfo['id']}/chat", headers=auth,
                       json={"message": "What is our CPL and ROI?"}).json()
    assert "CPL" in chat["message"]["content"] or "ROI" in chat["message"]["content"]


def test_builtin_agent_cannot_be_deleted(client, auth, seeded):
    agents = client.get("/api/agents", headers=auth).json()
    cfo = next(a for a in agents if a["slug"] == "growth-cfo")
    assert client.delete(f"/api/agents/{cfo['id']}", headers=auth).status_code == 403


def test_foreign_agent_returns_404(client, auth, seeded, other_auth):
    other_agent = client.post("/api/agents", headers=other_auth, json={
        "name": "Other Org Agent", "description": "Scoped away",
        "system_prompt": "You belong to another org.", "tools": [],
    }).json()
    assert client.post(f"/api/agents/{other_agent['id']}/chat", headers=auth,
                       json={"message": "hi"}).status_code == 404


def test_supervisor_routes_mention_and_plain_objective(client, auth, seeded):
    mention = client.post("/api/supervisor/message", headers=auth, json={
        "brand_id": seeded["brand_id"],
        "message": "@Growth CFO what is our ROI?",
    })
    assert mention.status_code == 200
    assert mention.json()["mode"] == "agent"

    plain = client.post("/api/supervisor/message", headers=auth, json={
        "brand_id": seeded["brand_id"],
        "message": "Launch a demand-gen campaign for finance leaders",
    })
    assert plain.status_code == 200
    assert plain.json()["mode"] == "task"
    assert plain.json()["task_id"]
