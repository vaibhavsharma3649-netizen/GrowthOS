def test_org_signup_returns_token_default_workspace_and_owner(client):
    r = client.post("/api/orgs", json={
        "name": "Acme Agency", "email": "owner@acme.test",
        "password": "secret123", "workspace_name": "Growth Lab",
    })
    assert r.status_code == 201
    body = r.json()
    assert body["workspace"]["name"] == "Growth Lab"
    assert body["user"]["role"] == "owner"
    assert body["access_token"]


def test_login_and_me(client):
    client.post("/api/orgs", json={
        "name": "Acme", "email": "a@b.test", "password": "secret123",
        "workspace_name": "W",
    })
    token = client.post("/api/auth/login", json={
        "email": "a@b.test", "password": "secret123",
    }).json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200 and me.json()["email"] == "a@b.test"
