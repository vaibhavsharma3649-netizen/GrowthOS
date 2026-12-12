from app.services.llm.factory import get_llm
from app.services.llm.prompts import STRATEGY_SYSTEM
from app.services.llm.schemas import StrategyOutput


async def run_strategy(db, brand, research, objective: str) -> StrategyOutput:
    provider = get_llm()
    report = research.output_json or {}
    context = {
        "brand_name": brand.name,
        "industry": brand.industry,
        "objective": objective,
        "positioning": report.get("positioning", ""),
        "icp": report.get("icp", ""),
        "opportunities": report.get("opportunities", []),
    }
    return await provider.generate_structured(
        STRATEGY_SYSTEM,
        f"Build a campaign strategy for {brand.name}. Objective: {objective}",
        StrategyOutput,
        "strategy",
        context,
    )
