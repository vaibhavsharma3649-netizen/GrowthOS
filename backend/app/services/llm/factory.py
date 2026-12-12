import httpx

from app.config import get_settings
from app.services.llm.base import FallbackProvider, LLMProvider
from app.services.llm.demo import DemoProvider
from app.services.llm.ollama import OllamaProvider
from app.services.llm.openai_compat import OpenAICompatibleProvider


def get_llm() -> LLMProvider:
    settings = get_settings()
    primary: LLMProvider | None = None
    if settings.llm_provider == "ollama":
        primary = OllamaProvider(settings.ollama_base_url, settings.ollama_model)
    elif settings.llm_provider == "openai" and settings.openai_base_url:
        primary = OpenAICompatibleProvider(
            settings.openai_base_url, settings.openai_api_key, settings.openai_model
        )
    if primary is None:
        return DemoProvider()
    return FallbackProvider(primary, DemoProvider())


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
