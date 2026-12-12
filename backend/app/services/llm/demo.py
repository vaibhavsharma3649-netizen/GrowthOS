from pydantic import BaseModel

from app.services.llm import fixtures


class DemoProvider:
    async def chat(self, system: str, messages: list[dict]) -> str:
        return fixtures.chat_reply(system, messages)

    async def generate_structured(
        self,
        system: str,
        prompt: str,
        schema: type[BaseModel],
        fixture_key: str,
        context: dict,
    ) -> BaseModel:
        data = fixtures.build(fixture_key, context)
        if "simulated" in schema.model_fields:
            data["simulated"] = True
        return schema.model_validate(data)
