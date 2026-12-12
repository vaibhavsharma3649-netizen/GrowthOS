from pathlib import Path


def test_csv_import_dedupes_normalized_email(client, auth, seeded):
    files = {"file": ("leads.csv", Path("tests/fixtures/leads.csv").read_bytes(), "text/csv")}
    r = client.post(f"/api/brands/{seeded['brand_id']}/leads/import", headers=auth, files=files)
    body = r.json()
    assert body["imported"] == 2
    assert body["duplicates"] == 1
    assert len(body["errors"]) == 1


def test_manual_duplicate_returns_409(client, auth, seeded):
    payload = {"brand_id": seeded["brand_id"], "name": "Ada", "email": "ada@example.com"}
    assert client.post("/api/leads", headers=auth, json=payload).status_code == 201
    payload["email"] = "  ADA@example.com "
    assert client.post("/api/leads", headers=auth, json=payload).status_code == 409
