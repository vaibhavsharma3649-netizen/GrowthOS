def test_create_task_runs_research_with_sources(client, auth, seeded, wait_task):
    r = client.post("/api/tasks", headers=auth, json={
        "brand_id": seeded["brand_id"],
        "objective": "Increase qualified demo bookings",
        "business_url": "https://stripe.com",
    })
    assert r.status_code == 202
    task = wait_task(client, auth, r.json()["id"])
    assert task["status"] == "completed"
    assert task["research"]["sources"]
    assert task["events"][0]["type"] == "status"


def test_research_fetch_failure_falls_back(client, auth, seeded, wait_task, monkeypatch):
    import app.services.research as research
    def boom(url, timeout=8.0):
        return {"ok": False, "url": url, "error": "timeout", "fetched_at": "2026-12-12T00:00:00Z"}
    monkeypatch.setattr(research, "fetch_page", boom)
    r = client.post("/api/tasks", headers=auth, json={
        "brand_id": seeded["brand_id"], "objective": "x",
        "business_url": "https://unreachable.invalid",
    })
    task = wait_task(client, auth, r.json()["id"])
    assert task["status"] == "completed"
    assert task["research"]["simulated"] is True
