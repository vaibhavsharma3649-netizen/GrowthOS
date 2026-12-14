from app.models import Workspace
from app.services.llm.factory import get_llm
from app.services.llm.prompts import COPY_SYSTEM, SCRIPT_SYSTEM
from app.services.llm.schemas import CopyOutput, CopyVariant, ScriptOutput


def _org_id(db, brand) -> str:
    workspace = db.get(Workspace, brand.workspace_id)
    return workspace.org_id if workspace else ""


def _ensure_three(result: CopyOutput, strategy, brand_name: str) -> CopyOutput:
    variants = list(result.variants[:3])
    concepts = strategy.concepts or []
    while len(variants) < 3:
        index = len(variants)
        concept = concepts[index % len(concepts)] if concepts else None
        variants.append(
            CopyVariant(
                headline=f"{brand_name}: measurable growth, faster",
                body="A focused offer with a clear proof point and one next step.",
                cta="See how it works",
                concept=concept.name if concept else "Fallback concept",
            )
        )
    result.variants = variants
    return result


async def run_copy(db, brand, strategy, objective: str) -> CopyOutput:
    provider = get_llm(db, _org_id(db, brand), "copy")
    context = {
        "brand_name": brand.name,
        "industry": brand.industry,
        "objective": objective,
        "concepts": [concept.model_dump() for concept in strategy.concepts],
        "messaging": strategy.messaging,
    }
    result = await provider.generate_structured(
        COPY_SYSTEM,
        f"Write three ad variants for {brand.name}. Objective: {objective}",
        CopyOutput,
        "copy",
        context,
    )
    return _ensure_three(result, strategy, brand.name)


async def run_script(db, brand, strategy, research, objective: str) -> ScriptOutput:
    provider = get_llm(db, _org_id(db, brand), "script")
    context = {
        "brand_name": brand.name,
        "industry": brand.industry,
        "objective": objective,
        "positioning": research.output_json.get("positioning", "") if research else "",
        "audiences": strategy.audiences,
        "messaging": strategy.messaging,
    }
    return await provider.generate_structured(
        SCRIPT_SYSTEM,
        f"Write a 30-second video script for {brand.name}. Objective: {objective}",
        ScriptOutput,
        "script",
        context,
    )


def format_script(script: ScriptOutput) -> str:
    beats = "\n".join(f"{index + 1}. {beat}" for index, beat in enumerate(script.beats))
    shots = "\n".join(f"- {shot}" for shot in script.shot_list)
    captions = "\n".join(f"- {caption}" for caption in script.captions)
    return (
        f"Hook: {script.hook}\n\n"
        f"Beats:\n{beats}\n\n"
        f"Shot list:\n{shots}\n\n"
        f"Captions:\n{captions}"
    ).strip()
