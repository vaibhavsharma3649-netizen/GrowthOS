from app.services.integrations import save_integration
from app.services.llm.factory import get_llm
from app.services.llm.openai_compat import OpenAICompatibleProvider


def _org_id(client, auth) -> str:
    return client.get("/api/auth/me", headers=auth).json()["org_id"]


def test_nvidia_config_routes_models_per_task(client, auth, db):
    org_id = _org_id(client, auth)
    save_integration(
        db,
        org_id,
        "openai",
        {
            "base_url": "https://integrate.api.nvidia.com/v1",
            "api_key": "nvapi-test",
            "model": "default-model",
            "research_model": "research-model",
            "strategy_model": "strategy-model",
            "copy_model": "copy-model",
            "script_model": "script-model",
            "chat_model": "chat-model",
        },
    )

    for task, expected in {
        "research": "research-model",
        "strategy": "strategy-model",
        "copy": "copy-model",
        "script": "script-model",
        "chat": "chat-model",
    }.items():
        provider = get_llm(db, org_id, task)
        assert isinstance(provider, OpenAICompatibleProvider)
        assert provider.base_url == "https://integrate.api.nvidia.com/v1"
        assert provider.model == expected


def test_task_model_falls_back_to_default_model(client, auth, db):
    org_id = _org_id(client, auth)
    save_integration(
        db,
        org_id,
        "openai",
        {
            "base_url": "https://integrate.api.nvidia.com/v1",
            "api_key": "nvapi-test",
            "model": "default-model",
            "research_model": "research-model",
        },
    )

    provider = get_llm(db, org_id, "script")
    assert provider.model == "default-model"


def test_agent_model_override_wins_over_task_model(client, auth, db):
    org_id = _org_id(client, auth)
    save_integration(
        db,
        org_id,
        "openai",
        {
            "base_url": "https://integrate.api.nvidia.com/v1",
            "api_key": "nvapi-test",
            "model": "default-model",
            "chat_model": "chat-model",
        },
    )

    provider = get_llm(db, org_id, "chat", model="agent-model")
    assert provider.model == "agent-model"
