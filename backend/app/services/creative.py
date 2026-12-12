from app.services.llm.factory import get_llm
from app.services.llm.prompts import COPY_SYSTEM
from app.services.llm.schemas import CopyOutput, CopyVariant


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
    provider = get_llm()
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
