import httpx

from app.config import get_settings
from app.services.llm.base import LLMProvider
from app.services.llm.demo import DemoProvider
from app.services.llm.ollama import OllamaProvider
from app.services.llm.openai_compat import OpenAICompatibleProvider

TASK_MODEL_FIELDS = {
    "research": "research_model",
    "strategy": "strategy_model",
    "copy": "copy_model",
    "script": "script_model",
    "chat": "chat_model",
}


def get_llm(db=None, org_id: str | None = None, task: str | None = None, model: str = "") -> LLMProvider:
    settings = get_settings()
    config: dict = {}
    if db is not None and org_id:
        from app.services.integrations import get_integration_config

        config = get_integration_config(db, org_id, "openai")

    base_url = config.get("base_url", "")
    api_key = config.get("api_key", "")
    default_model = config.get("model", "")
    if not config and settings.llm_provider == "openai":
        base_url = settings.openai_base_url
        api_key = settings.openai_api_key
        default_model = settings.openai_model

    task_model = config.get(TASK_MODEL_FIELDS[task], "") if task in TASK_MODEL_FIELDS else ""
    chosen_model = model or task_model or default_model
    if api_key:
        base_url = base_url or "https://integrate.api.nvidia.com/v1"
        chosen_model = chosen_model or "meta/llama-3.1-8b-instruct"

    primary: LLMProvider | None = None
    if base_url and chosen_model:
        primary = OpenAICompatibleProvider(base_url, api_key, chosen_model, timeout=90.0)
    elif not config and settings.llm_provider == "ollama":
        primary = OllamaProvider(settings.ollama_base_url, settings.ollama_model)
    if primary is not None:
        return primary
    if settings.llm_provider == "demo":
        return DemoProvider()
    raise RuntimeError("No real LLM provider is configured. Save your API key in Integrations.")


def llm_health() -> dict:
    settings = get_settings()
    result = {"provider": settings.llm_provider, "fallback": "demo", "ok": True}
    if settings.llm_provider != "ollama":
        return result
    try:
        response = httpx.get(f"{settings.ollama_base_url.rstrip('/')}/api/tags", timeout=1.5)
        result["ok"] = response.status_code == 200
    except Exception:
        result["ok"] = False
    return result
