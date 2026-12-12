from typing import Protocol, runtime_checkable

from pydantic import BaseModel


@runtime_checkable
class LLMProvider(Protocol):
    async def chat(self, system: str, messages: list[dict]) -> str: ...

    async def generate_structured(
        self,
        system: str,
        prompt: str,
        schema: type[BaseModel],
        fixture_key: str,
        context: dict,
    ) -> BaseModel: ...


class FallbackProvider:
    def __init__(self, primary: LLMProvider, fallback: LLMProvider):
        self.primary = primary
        self.fallback = fallback

    async def chat(self, system: str, messages: list[dict]) -> str:
        try:
            return await self.primary.chat(system, messages)
        except Exception:
            return await self.fallback.chat(system, messages)

    async def generate_structured(
        self,
        system: str,
        prompt: str,
        schema: type[BaseModel],
        fixture_key: str,
        context: dict,
    ) -> BaseModel:
        used_fallback = False
        try:
            result = await self.primary.generate_structured(
                system, prompt, schema, fixture_key, context
            )
        except Exception:
            used_fallback = True
            result = await self.fallback.generate_structured(
                system, prompt, schema, fixture_key, context
            )
        if used_fallback and "simulated" in type(result).model_fields:
            result.simulated = True
        return result
