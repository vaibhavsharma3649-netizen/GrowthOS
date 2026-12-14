from app.models import Lead

def test_discovery_options(client, auth):
    response = client.get("/api/discovery/options", headers=auth)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["default"] == "web_design"
    assert any(item["key"] == "web_design" for item in body["lead_types"])


def test_sample_discovery_and_import(client, seeded):
    headers = seeded["auth"]
    before = len(client.get(f"/api/leads?brand_id={seeded['brand_id']}", headers=headers).json())
    response = client.post(
        f"/api/brands/{seeded['brand_id']}/leads/discover",
        headers=headers,
        json={"sample": True, "max_leads": 10},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["sample"] is True
    assert body["leads_total"] > 0
    lead = body["leads"][0]
    assert lead["external_id"].startswith("leadgen:")
    assert lead["company"]
    assert isinstance(lead["reasons"], list) and lead["reasons"]

    imported = client.post(
        f"/api/brands/{seeded['brand_id']}/leads/import-discovered",
        headers=headers,
        json={"leads": body["leads"]},
    )
    assert imported.status_code == 200, imported.text
    assert imported.json()["imported"] == body["leads_total"]
    after = client.get(f"/api/leads?brand_id={seeded['brand_id']}", headers=headers).json()
    assert len(after) == before + body["leads_total"]

    again = client.post(
        f"/api/brands/{seeded['brand_id']}/leads/import-discovered",
        headers=headers,
        json={"leads": body["leads"]},
    )
    assert again.json()["duplicates"] == body["leads_total"]


def test_discovery_requires_market(client, seeded):
    response = client.post(
        f"/api/brands/{seeded['brand_id']}/leads/discover",
        headers=seeded["auth"],
        json={"sample": False, "market": ""},
    )
    assert response.status_code == 422
    assert "city" in response.text.lower()


def test_discovery_brand_is_tenant_scoped(client, seeded, other_auth):
    response = client.post(
        f"/api/brands/{seeded['brand_id']}/leads/discover",
        headers=other_auth,
        json={"sample": True},
    )
    assert response.status_code == 404


def test_discovery_import_requires_selection(client, seeded):
    response = client.post(
        f"/api/brands/{seeded['brand_id']}/leads/import-discovered",
        headers=seeded["auth"],
        json={"leads": []},
    )
    assert response.status_code == 422
