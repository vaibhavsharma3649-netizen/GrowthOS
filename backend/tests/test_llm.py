import asyncio

from app.services.llm.demo import DemoProvider
from app.services.llm.base import FallbackProvider
from app.services.llm.schemas import ResearchOutput


def test_demo_structured_research_is_valid_and_sourced():
    report = asyncio.run(DemoProvider().generate_structured(
        "research", "profile stripe", ResearchOutput, "research",
        {"brand_name": "Stripe", "url": "https://stripe.com"},
    ))
    assert report.business_name == "Stripe"
    assert report.sources and report.sources[0].kind == "verified"


def test_fallback_provider_uses_demo_on_invalid_json():
    class Broken:
        async def generate_structured(self, *a, **k):
            raise ValueError("invalid json")
        async def chat(self, *a, **k):
            raise RuntimeError("down")
    provider = FallbackProvider(Broken(), DemoProvider())
    report = asyncio.run(provider.generate_structured(
        "research", "x", ResearchOutput, "research", {"brand_name": "Stripe"},
    ))
    assert isinstance(report, ResearchOutput)
