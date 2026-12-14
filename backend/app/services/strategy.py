from app.models import Workspace
from app.services.llm.factory import get_llm
from app.services.llm.prompts import STRATEGY_SYSTEM
from app.services.llm.schemas import StrategyOutput


async def run_strategy(db, brand, research, objective: str) -> StrategyOutput:
    workspace = db.get(Workspace, brand.workspace_id)
    provider = get_llm(db, workspace.org_id, "strategy")
    report = research.output_json or {}
    context = {
        "brand_name": brand.name,
        "industry": brand.industry,
        "objective": objective,
        "positioning": report.get("positioning", ""),
        "icp": report.get("icp", ""),
        "opportunities": report.get("opportunities", []),
        "competitors": report.get("competitors", []),
        "audience_pain_points": [pain for audience in report.get("audiences", []) for pain in audience.get("pain_points", [])],
        "trends": report.get("trends", []),
        "sources": report.get("sources", []),
    }
    return await provider.generate_structured(
        STRATEGY_SYSTEM,
        f"Build a campaign strategy for {brand.name}. Objective: {objective}",
        StrategyOutput,
        "strategy",
        context,
    )
