def test_task_validation_rejects_bad_inputs(client, auth, seeded):
    bad_payloads = [
        {"brand_id": seeded["brand_id"], "objective": "   ", "business_url": "https://example.com"},
        {"brand_id": seeded["brand_id"], "objective": "Grow", "business_url": ""},
        {"brand_id": seeded["brand_id"], "objective": "Grow", "business_url": "not-a-url"},
        {"brand_id": seeded["brand_id"], "objective": "Grow", "business_url": "javascript:alert(1)"},
    ]
    for payload in bad_payloads:
        res = client.post("/api/tasks", headers=auth, json=payload)
        assert res.status_code == 422, f"Expected 422 for {payload}, got {res.status_code}"


def test_supervisor_rejects_empty_message(client, auth, seeded):
    res = client.post(
        "/api/supervisor/message",
        headers=auth,
        json={"brand_id": seeded["brand_id"], "message": "   "},
    )
    assert res.status_code == 422


def test_lead_score_override_bounds_and_no_duplicate_reasons(client, auth, seeded):
    created = client.post(
        "/api/leads",
        headers=auth,
        json={"brand_id": seeded["brand_id"], "name": "Sam", "email": "sam@example.com"},
    )
    assert created.status_code == 201
    lead_id = created.json()["id"]

    assert client.patch(f"/api/leads/{lead_id}", headers=auth, json={"score_override": -5}).status_code == 422
    assert client.patch(f"/api/leads/{lead_id}", headers=auth, json={"score_override": 105}).status_code == 422

    first = client.patch(f"/api/leads/{lead_id}", headers=auth, json={"score_override": 82})
    assert first.status_code == 200
    second = client.patch(f"/api/leads/{lead_id}", headers=auth, json={"score_override": 88})
    assert second.status_code == 200
    overrides = [r for r in second.json()["reasons"] if r["code"] == "manual_override"]
    assert len(overrides) == 1


def test_discovery_rejects_zero_max_leads(client, auth, seeded):
    res = client.post(
        f"/api/brands/{seeded['brand_id']}/leads/discover",
        headers=auth,
        json={"market": "austin_tx", "max_leads": 0, "sample": True},
    )
    assert res.status_code == 422


def test_scoring_differentiates_low_and_high_signal_leads():
    from app.services.scoring import LeadScorer

    scorer = LeadScorer.default()
    low_score, _ = scorer.score({
        "source_score": 0.2, "company_size": 15, "seniority": 0,
        "engagement_count": 0, "has_phone": 0, "budget_signal": 0.0,
    })
    high_score, _ = scorer.score({
        "source_score": 0.9, "company_size": 1200, "seniority": 3,
        "engagement_count": 9, "has_phone": 1, "budget_signal": 0.9,
    })
    assert low_score < high_score
    assert low_score < 90


def test_cfo_chat_varies_by_prompt(client, auth, seeded):
    agents = client.get("/api/agents", headers=auth).json()
    cfo = next(a for a in agents if "cfo" in a["slug"].lower())

    r1 = client.post(
        f"/api/agents/{cfo['id']}/chat",
        headers=auth,
        json={"brand_id": seeded["brand_id"], "message": "How should we scale our budget?"},
    )
    r2 = client.post(
        f"/api/agents/{cfo['id']}/chat",
        headers=auth,
        json={"brand_id": seeded["brand_id"], "message": "What is our unit CPL cost?"},
    )
    assert r1.status_code == 200 and r2.status_code == 200
    assert r1.json()["message"]["content"] != r2.json()["message"]["content"]


def test_logout_revokes_token(client, seeded):
    token = seeded["auth"]["Authorization"].split(" ", 1)[1]
    headers = {"Authorization": f"Bearer {token}"}
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.post("/api/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_activity_includes_actor_email_and_lead_audit(client, auth, seeded):
    res = client.post(
        "/api/leads",
        headers=auth,
        json={"brand_id": seeded["brand_id"], "name": "Audit Lead", "email": "audit@example.com"},
    )
    assert res.status_code == 201
    items = client.get("/api/activity", headers=auth).json()
    lead_events = [item for item in items if item["action"] == "lead.created"]
    assert lead_events
    assert lead_events[0]["user_email"] is not None
    assert "Audit Lead" in lead_events[0]["meta"]["message"]


def test_all_builtin_agents_distinct_tasks(client, auth, seeded):
    agents = client.get("/api/agents", headers=auth).json()
    slugs = {a["slug"] for a in agents}
    assert {"competitor-analyst", "growth-cfo", "creative-director", "ad-image-generator"}.issubset(slugs)

    tasks = [
        ("competitor-analyst", "Compare Stripe vs Adyen enterprise pricing"),
        ("growth-cfo", "How should we scale our budget?"),
        ("creative-director", "Write a LinkedIn carousel for finance leaders"),
        ("ad-image-generator", "Generate an Instagram ad for Q4 billing automation"),
    ]
    replies = {}
    for slug, prompt in tasks:
        agent = next(a for a in agents if a["slug"] == slug)
        res = client.post(
            f"/api/agents/{agent['id']}/chat",
            headers=auth,
            json={"brand_id": seeded["brand_id"], "message": prompt},
        )
        assert res.status_code == 200, res.text
        msg = res.json()["message"]
        replies[slug] = msg["content"]
        if slug == "ad-image-generator":
            assert any(t["name"] == "image_generation" for t in msg["tool_calls"])
            assert "/media/" in msg["content"]

    assert len(set(replies.values())) == 4
