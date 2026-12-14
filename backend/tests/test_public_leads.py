def test_public_brand_info_and_lead_capture(client, seeded, auth):
    brand_id = seeded["brand_id"]

    public_brand = client.get(f"/api/public/brands/{brand_id}")
    assert public_brand.status_code == 200
    assert public_brand.json()["name"] == "Stripe"

    response = client.post(
        f"/api/public/brands/{brand_id}/leads",
        json={
            "name": "Web Lead",
            "email": " Web@Example.com ",
            "company": "Acme",
            "phone": "555-0100",
            "message": "Need help with billing.",
            "website": "",
        },
    )
    assert response.status_code == 201
    assert response.json()["duplicate"] is False

    leads = client.get(f"/api/leads?brand_id={brand_id}", headers=auth).json()
    lead = next(item for item in leads if item["email"] == "web@example.com")
    assert lead["source"] == "website"
    assert lead["notes"] == "Need help with billing."


def test_public_duplicate_does_not_create_another_lead(client, seeded, auth):
    brand_id = seeded["brand_id"]
    payload = {"name": "Repeat", "email": "repeat@example.com", "message": "First"}

    first = client.post(f"/api/public/brands/{brand_id}/leads", json=payload)
    second = client.post(f"/api/public/brands/{brand_id}/leads", json=payload)

    assert first.status_code == 201
    assert second.status_code == 201
    assert second.json()["duplicate"] is True
    leads = client.get(f"/api/leads?brand_id={brand_id}", headers=auth).json()
    assert len([item for item in leads if item["email"] == "repeat@example.com"]) == 1


def test_public_honeypot_and_invalid_email_do_not_create_leads(client, seeded, auth):
    brand_id = seeded["brand_id"]

    spam = client.post(
        f"/api/public/brands/{brand_id}/leads",
        json={"email": "spam@example.com", "website": "https://spam.example"},
    )
    invalid = client.post(
        f"/api/public/brands/{brand_id}/leads",
        json={"email": "not-an-email"},
    )

    assert spam.status_code == 201
    assert invalid.status_code == 422
    leads = client.get(f"/api/leads?brand_id={brand_id}", headers=auth).json()
    emails = {item["email"] for item in leads}
    assert "spam@example.com" not in emails
    assert "not-an-email" not in emails
