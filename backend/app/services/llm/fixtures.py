from app.services.llm.schemas import (
    Audience,
    Competitor,
    Concept,
    CopyOutput,
    CopyVariant,
    ResearchOutput,
    ScriptOutput,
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
                source_url=url,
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
                source_finding="Buyers prioritize measurable time-to-value.",
            ),
            Concept(
                name="Audit-ready growth",
                angle="Make finance the hero with clean reporting and payback.",
                copy_direction="Lead with control, predictability, and numbers.",
                hypothesis="Finance buyers unlock larger budgets.",
                source_finding="Buyers expect measurable outcomes and transparent pricing.",
            ),
            Concept(
                name="Narrow wedge",
                angle="Solve one painful workflow before selling the platform.",
                copy_direction="Single outcome, single CTA.",
                hypothesis="Lower friction increases demo conversion.",
                source_finding="Teams are reducing tool count and demanding integrated workflows.",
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
                research_finding="Buyers prioritize measurable time-to-value.",
            ),
            CopyVariant(
                headline="Growth your CFO can sign off on",
                body=(
                    "Clean attribution, predictable spend, and a payback story that survives "
                    "the board meeting."
                ),
                cta="Book a finance demo",
                concept="Audit-ready growth",
                research_finding="Buyers expect measurable outcomes and transparent pricing.",
            ),
            CopyVariant(
                headline="One painful workflow, solved this week",
                body=(
                    f"Start with the highest-friction step in your {industry} funnel. "
                    "Prove the lift before expanding."
                ),
                cta="Get the wedge plan",
                concept="Narrow wedge",
                research_finding="Teams are reducing tool count and demanding integrated workflows.",
            ),
        ],
        simulated=True,
    )
    return data.model_dump()


def _script(context: dict) -> dict:
    brand = _brand(context)
    objective = _objective(context)
    data = ScriptOutput(
        title=f"Prove {brand} pays for itself in 30 seconds",
        hook="Your team is paying for growth tools that cannot prove they work.",
        beats=[
            f"Name the pain: disconnected {brand} workflows hide the real cost.",
            "Show the before/after: one workflow, one clear metric.",
            "Close on the offer: " + objective.lower() + ".",
        ],
        shot_list=[
            "Close-up: marketer juggling three dashboards.",
            "Screen recording: single pipeline view with cost per qualified lead.",
            "Founder to camera: 'Start with the smallest test that proves payback.'",
        ],
        captions=[
            "Too many tools. Too little proof.",
            "One workflow. Clear payback.",
            "Book the ROI walkthrough.",
        ],
        cta="Book the ROI walkthrough",
        simulated=True,
    )
    return data.model_dump()


def build(fixture_key: str, context: dict) -> dict:
    builders = {"research": _research, "strategy": _strategy, "copy": _copy, "script": _script}
    if fixture_key not in builders:
        raise KeyError(f"unknown fixture: {fixture_key}")
    return builders[fixture_key](context)


def chat_reply(system: str, messages: list[dict]) -> str:
    user_text = ""
    for message in reversed(messages):
        if message.get("role") == "user":
            user_text = str(message.get("content", "")).strip()
            break
    topic = user_text[:160] if user_text else "this brand"
    lower = f"{system} {user_text}".lower()
    if "growth cfo" in lower or "roi" in lower or "cpl" in lower or "cac" in lower:
        return (
            f"Finance view on '{topic}' (simulated demo data):\n"
            "- Track cost per qualified lead first; raw CPL hides lead quality.\n"
            "- CAC payback = CAC / monthly gross margin per customer. Target under 12 months.\n"
            "- Hold budget until a campaign proves payback; then scale the winning concept."
        )
    if "competitor" in lower:
        return (
            f"Competitor brief for '{topic}' (simulated unless live-sourced):\n"
            "- Incumbent positioning: broad feature suite, slower onboarding, higher enterprise lock-in.\n"
            "- Wedge opportunity: lead with faster time-to-value, transparent pricing, and measurable ROI.\n"
            "- Recommended move: run a side-by-side comparison landing page and verify live pricing before launch."
        )
    if "ad & image" in lower or "ad-image" in lower or "image generator" in lower:
        return (
            f"Ad & Visual Concept for '{topic}' (simulated demo):\n"
            "- Headline: Ship faster with measurable pipeline impact\n"
            "- Primary text: Built for teams replacing manual workflows with automated execution.\n"
            "- Visual direction: Clean high-contrast product hero with bold focal metric and clear CTA button.\n"
            "- CTA: Start free trial"
        )
    if "creative" in lower:
        return (
            f"Creative concepts for '{topic}' (simulated demo):\n"
            f"- Hook 1 (Outcome): Cut manual work in half on {topic[:60]}.\n"
            "- Hook 2 (Proof): One workspace from signal to booked meeting.\n"
            "- Hook 3 (Direct CTA): See how it runs on your own URL in 60 seconds.\n"
            "- Keep each visual focused on a single message and label simulated assets."
        )
    return (
        f"Working response for '{topic}' (simulated demo):\n"
        "- Audience & angle: focus on the sharpest pain point and one measurable outcome.\n"
        "- Next step: launch a small 7-day test, track qualified leads, and iterate on the winning hook."
    )
