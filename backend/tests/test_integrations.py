from app.models import Integration


def by_provider(body):
    return {item["provider"]: item for item in body["items"]}


def test_integration_list_hides_unconfigured_state(client, auth):
    response = client.get("/api/integrations", headers=auth)
    assert response.status_code == 200
    items = by_provider(response.json())
    assert set(items) == {"tavily", "google", "openai", "image", "leadgen"}
    assert items["tavily"]["configured"] is False
    assert items["google"]["status"] == "not_configured"
    assert items["image"]["status"] == "built_in"
    assert response.json()["onboarding_required"] is True


def test_save_tavily_encrypts_and_masks_key(client, auth, db):
    response = client.put(
        "/api/integrations/tavily",
        headers=auth,
        json={"config": {"api_key": "tvly-secret-123456"}},
    )
    assert response.status_code == 200, response.text
    body = response.json()
    tavily = by_provider(body)["tavily"]
    assert tavily["configured"] is True
    assert tavily["status"] == "configured"
    assert tavily["details"]["api_key"] == "••••3456"
    assert "tvly-secret-123456" not in response.text

    row = db.query(Integration).filter_by(provider="tavily").one()
    assert "tvly-secret-123456" not in row.config_encrypted


def test_google_credentials_wait_for_oauth(client, auth):
    response = client.put(
        "/api/integrations/google",
        headers=auth,
        json={"config": {"client_id": "client.apps.googleusercontent.com", "client_secret": "gsecret"}},
    )
    assert response.status_code == 200, response.text
    google = by_provider(response.json())["google"]
    assert google["configured"] is True
    assert google["is_connected"] is False
    assert google["status"] == "needs_oauth"
    assert "gsecret" not in response.text


def test_required_ready_after_tavily_and_google(client, auth):
    client.put("/api/integrations/tavily", headers=auth, json={"config": {"api_key": "tvly-test-key"}})
    response = client.put(
        "/api/integrations/google",
        headers=auth,
        json={"config": {"client_id": "client-id", "client_secret": "client-secret"}},
    )
    assert response.json()["required_ready"] is True
    assert response.json()["onboarding_required"] is False


def test_missing_required_field_rejected(client, auth):
    response = client.put("/api/integrations/tavily", headers=auth, json={"config": {}})
    assert response.status_code == 422
    assert "Missing required field" in response.text


def test_unknown_provider_rejected(client, auth):
    assert client.put("/api/integrations/nope", headers=auth, json={"config": {}}).status_code == 404
    assert client.delete("/api/integrations/nope", headers=auth).status_code == 404
    assert client.post("/api/integrations/nope/test", headers=auth).status_code == 404


def test_disconnect_removes_credentials(client, auth):
    client.put("/api/integrations/tavily", headers=auth, json={"config": {"api_key": "tvly-test"}})
    response = client.delete("/api/integrations/tavily", headers=auth)
    assert response.status_code == 200
    assert by_provider(response.json())["tavily"]["configured"] is False


def test_builtin_test_needs_no_key(client, auth):
    response = client.post("/api/integrations/image/test", headers=auth)
    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_integrations_are_org_scoped(client, auth, other_auth):
    client.put("/api/integrations/tavily", headers=auth, json={"config": {"api_key": "tvly-org-one"}})
    other = by_provider(client.get("/api/integrations", headers=other_auth).json())
    assert other["tavily"]["configured"] is False

def test_google_connect_url_requires_saved_credentials(client, auth):
    response = client.get("/api/integrations/google/connect", headers=auth)
    assert response.status_code == 422
    assert "client ID" in response.text


def test_google_connect_url_contains_oauth_parameters(client, auth):
    client.put(
        "/api/integrations/google",
        headers=auth,
        json={"config": {"client_id": "client-id.apps.googleusercontent.com", "client_secret": "secret"}},
    )
    response = client.get("/api/integrations/google/connect", headers=auth)
    assert response.status_code == 200, response.text
    url = response.json()["url"]
    assert url.startswith("https://accounts.google.com/o/oauth2/v2/auth?")
    assert "gmail.send" in url
    assert "calendar.events" in url
    assert "redirect_uri=http%3A%2F%2Flocalhost%3A8000%2Fapi%2Fintegrations%2Fgoogle%2Fcallback" in url
    assert "state=" in url


def test_google_test_connection_waits_for_oauth(client, auth):
    client.put(
        "/api/integrations/google",
        headers=auth,
        json={"config": {"client_id": "client-id", "client_secret": "secret"}},
    )
    response = client.post("/api/integrations/google/test", headers=auth)
    assert response.status_code == 200
    assert response.json()["status"] == "needs_oauth"


def test_google_callback_rejects_bad_state(client):
    response = client.get(
        "/api/integrations/google/callback?code=abc&state=bad",
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert "google=error" in response.headers["location"]


def test_google_callback_handles_denied_consent(client):
    response = client.get(
        "/api/integrations/google/callback?error=access_denied&state=x",
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert "access_denied" in response.headers["location"]
