def _signup(client, name, email):
    r = client.post("/api/orgs", json={
        "name": name, "email": email, "password": "secret123",
        "workspace_name": "W",
    })
    body = r.json()
    return body["access_token"], body["workspace"]["id"]


def test_second_org_cannot_read_first_brand(client):
    token_a, ws_a = _signup(client, "A", "a@a.test")
    token_b, _ = _signup(client, "B", "b@b.test")
    brand = client.post("/api/brands", headers={"Authorization": f"Bearer {token_a}"}, json={
        "workspace_id": ws_a, "name": "Client A", "website_url": "https://stripe.com",
        "industry": "Fintech", "brand_voice": "Direct",
    }).json()
    r = client.get(f"/api/brands/{brand['id']}", headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 404


def test_viewer_cannot_create_brand(client, db):
    from app.models import User
    from app.security import hash_password
    token, ws_id = _signup(client, "A", "owner@a.test")
    owner = db.query(User).filter_by(email="owner@a.test").one()
    db.add(User(org_id=owner.org_id, workspace_id=ws_id, email="viewer@a.test",
                password_hash=hash_password("secret123"), role="viewer"))
    db.commit()
    viewer_token = client.post("/api/auth/login", json={
        "email": "viewer@a.test", "password": "secret123",
    }).json()["access_token"]
    r = client.post("/api/brands", headers={"Authorization": f"Bearer {viewer_token}"}, json={
        "workspace_id": ws_id, "name": "Nope", "website_url": "https://example.com",
        "industry": "Test", "brand_voice": "Neutral",
    })
    assert r.status_code == 403
