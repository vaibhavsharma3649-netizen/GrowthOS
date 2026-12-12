def test_dashboard_totals_match_seeded_metrics(client, auth, seeded):
    r = client.get(f"/api/brands/{seeded['brand_id']}/dashboard", headers=auth)
    assert r.status_code == 200
    body = r.json()
    assert body["totals"]["impressions"] == seeded["metrics"]["impressions"]
    assert body["totals"]["clicks"] == seeded["metrics"]["clicks"]
    assert body["simulated"] is True
    assert sum(body["score_buckets"].values()) == len(seeded["leads"])


def test_empty_brand_returns_zeros(client, auth):
    ws_id = client.get("/api/workspaces", headers=auth).json()[0]["id"]
    brand = client.post("/api/brands", headers=auth, json={
        "workspace_id": ws_id, "name": "Empty", "website_url": "https://example.com",
        "industry": "Test", "brand_voice": "Neutral",
    }).json()
    body = client.get(f"/api/brands/{brand['id']}/dashboard", headers=auth).json()
    assert body["totals"]["impressions"] == 0
    assert body["latest_metric_at"] is None
