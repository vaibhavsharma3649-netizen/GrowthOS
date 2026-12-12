from app.services.llm.schemas import (
    Audience,
    Competitor,
    Concept,
    CopyOutput,
    CopyVariant,
    ResearchOutput,
    Source,
    StrategyOutput,
    Trend,
)


def _brand(context: dict) -> str:
    return (context.get("brand_name") or context.get("business_name") or "Your Brand").strip()


def _industry(context: dict) -> str:
    return (context.get("industry") or "B2B software").strip()


def _objective(context: dict) -> str:
    return (context.get("objective") or "Increase qualified demand").strip()


def _research(context: dict) -> dict:
    brand = _brand(context)
    url = (context.get("url") or context.get("business_url") or "").strip()
    industry = _industry(context)
    fetched_at = context.get("fetched_at") or "2026-12-12T00:00:00Z"
    excerpt = context.get("excerpt") or (
        f"{brand} helps teams in {industry} grow through a focused, reliable product."
    )
    sources = []
    if url:
        sources.append(
            Source(
                url=url,
                title=context.get("title") or brand,
                fetched_at=fetched_at,
                excerpt=excerpt[:600],
                kind="verified",
            )
        )
    sources.append(
        Source(
            url="https://example.com/industry-report",
            title=f"{industry} buying trends",
            excerpt="Hypothesis: buyers consolidate tools and prioritize measurable payback.",
            kind="hypothesis",
        )
    )
    data = ResearchOutput(
        business_name=brand,
        positioning=f"{brand} is positioned as a practical solution for {industry} teams.",
        industry=industry,
        icp=(
            "Decision-makers at growing companies who need measurable results, "
            "fast implementation, and low operational overhead."
        ),
        competitors=[
            Competitor(
                name="Incumbent suite",
                positioning="Broad platform with high switching cost.",
                evidence="Hypothesis from category norms.",
                confidence=0.45,
            ),
            Competitor(
                name="Point solution",
                positioning="Cheaper single-feature tool.",
                evidence="Hypothesis from typical market segmentation.",
                confidence=0.4,
            ),
        ],
        audiences=[
            Audience(
                name="Growth lead",
                pain_points=["Too many tools", "Hard to prove ROI"],
                motivations=["Faster pipeline", "Clear reporting"],
            ),
            Audience(
                name="Finance operator",
                pain_points=["Unreliable forecasts", "Manual reconciliation"],
                motivations=["Predictable spend", "Audit-ready data"],
            ),
        ],
        trends=[
            Trend(
                title="Consolidation",
                summary="Teams are reducing tool count and demanding integrated workflows.",
                source_url=url,
            ),
            Trend(
                title="Proof over promises",
                summary="Buyers expect measurable outcomes and transparent pricing.",
                source_url="https://example.com/industry-report",
            ),
        ],
        opportunities=[
            "Lead with measurable time-to-value.",
            "Package an audit-ready reporting story for finance buyers.",
            "Use a narrow wedge offer before expanding the platform story.",
        ],
        sources=sources,
        simulated=True,
    )
    return data.model_dump()


def _strategy(context: dict) -> dict:
    brand = _brand(context)
    objective = _objective(context)
    data = StrategyOutput(
        audiences=[
            "Growth and demand-gen leaders",
            "Finance and RevOps operators",
        ],
        messaging=[
            f"{brand} turns {objective.lower()} into a measurable pipeline motion.",
            "One workflow, fewer handoffs, clearer payback.",
            "Start with a narrow wedge, prove ROI, then expand.",
        ],
        platforms=["LinkedIn", "Founder-led email", "Landing page"],
        kpis=["Qualified demos", "Cost per qualified lead", "Pipeline created", "Payback period"],
        budget_split={"linkedin": 55, "email": 25, "content": 20},
        concepts=[
            Concept(
                name="Time to value",
                angle="Show how fast a team reaches the first measurable win.",
                copy_direction="Concrete before/after with a short proof point.",
                hypothesis="Speed is a stronger hook than feature depth.",
            ),
            Concept(
                name="Audit-ready growth",
                angle="Make finance the hero with clean reporting and payback.",
                copy_direction="Lead with control, predictability, and numbers.",
                hypothesis="Finance buyers unlock larger budgets.",
            ),
            Concept(
                name="Narrow wedge",
                angle="Solve one painful workflow before selling the platform.",
                copy_direction="Single outcome, single CTA.",
                hypothesis="Lower friction increases demo conversion.",
            ),
        ],
        experiments=[
            "A/B test proof-led vs. pain-led headlines.",
            "Test a finance-specific landing page against the general page.",
        ],
        simulated=True,
    )
    return data.model_dump()


def _copy(context: dict) -> dict:
    brand = _brand(context)
    industry = _industry(context)
    data = CopyOutput(
        variants=[
            CopyVariant(
                headline=f"Prove {brand} pays for itself",
                body=(
                    f"See the fastest path from {industry} spend to qualified pipeline, "
                    "with reporting your finance team can trust."
                ),
                cta="See the ROI model",
                concept="Time to value",
            ),
            CopyVariant(
                headline="Growth your CFO can sign off on",
                body=(
                    "Clean attribution, predictable spend, and a payback story that survives "
                    "the board meeting."
                ),
                cta="Book a finance demo",
                concept="Audit-ready growth",
            ),
            CopyVariant(
                headline="One painful workflow, solved this week",
                body=(
                    f"Start with the highest-friction step in your {industry} funnel. "
                    "Prove the lift before expanding."
                ),
                cta="Get the wedge plan",
                concept="Narrow wedge",
            ),
        ],
        simulated=True,
    )
    return data.model_dump()


def build(fixture_key: str, context: dict) -> dict:
    builders = {"research": _research, "strategy": _strategy, "copy": _copy}
    if fixture_key not in builders:
        raise KeyError(f"unknown fixture: {fixture_key}")
    return builders[fixture_key](context)


def chat_reply(system: str, messages: list[dict]) -> str:
    user_text = ""
    for message in reversed(messages):
        if message.get("role") == "user":
            user_text = str(message.get("content", ""))
            break
    lower = f"{system} {user_text}".lower()
    if "growth cfo" in lower or "roi" in lower or "cpl" in lower or "cac" in lower:
        return (
            "Finance view (simulated demo data):\n"
            "- Track cost per qualified lead first; raw CPL hides quality.\n"
            "- CAC payback = CAC / monthly gross margin per customer. Target under 12 months.\n"
            "- Hold budget until a campaign proves payback; then scale the winning concept.\n"
            "- All numbers here come from seeded, clearly labelled demo metrics."
        )
    if "competitor" in lower:
        return (
            "Competitor brief (hypothesis unless sourced):\n"
            "- Incumbent suite: broad, sticky, slower to implement.\n"
            "- Point tools: cheap entry, but create integration and reporting debt.\n"
            "- Best wedge: measurable time-to-value plus audit-ready reporting.\n"
            "- Confirm pricing and positioning against the live sites before quoting them."
        )
    if "creative" in lower:
        return (
            "Creative direction (simulated demo):\n"
            "- Hook: a measurable outcome in the first line.\n"
            "- Proof: one concrete number or before/after.\n"
            "- CTA: one action, matched to the audience's buying stage.\n"
            "- Keep the visual to one idea and label simulated assets."
        )
    return (
        "Here is a concise working answer from the demo agent:\n"
        f"- Objective: {user_text[:160] or 'clarify the goal'}\n"
        "- Next step: define the audience, the measurable outcome, and the smallest test.\n"
        "- Assumption: this response uses deterministic demo fixtures, not a live model."
    )
