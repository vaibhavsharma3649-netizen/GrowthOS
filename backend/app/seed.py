import argparse
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from app.config import get_settings
from app.db import Base, SessionLocal, engine
from app.models import (
    Agent,
    AuditLog,
    Brand,
    Campaign,
    Creative,
    Lead,
    Metric,
    Organization,
    ResearchReport,
    Task,
    User,
    Workspace,
    new_id,
)
from app.security import hash_password
from app.services.images import make_svg

DEMO_EMAIL = "demo@svc.local"
DEMO_PASSWORD = "demo1234"

BUILTIN_AGENTS = [
    {
        "name": "Competitor Analyst",
        "slug": "competitor-analyst",
        "description": "Tracks competitor positioning, offers, and channel moves.",
        "system_prompt": (
            "You are the Competitor Analyst for a growth agency. Compare the client with "
            "named competitors, cite sources where possible, and flag assumptions. "
            "Keep answers to a short brief with 3-5 bullet points."
        ),
        "tools": ["research.sources", "campaign.sources"],
        "output_kind": "text",
    },
    {
        "name": "Growth CFO",
        "slug": "growth-cfo",
        "description": "Finance and ROI specialist for budgets, CPL, CAC, and payback.",
        "system_prompt": (
            "You are the Growth CFO, a finance and ROI specialist embedded in a marketing "
            "workspace. Answer with numbers, formulas, and clear assumptions. Cover budget, "
            "cost per lead, CAC, payback, and expected return. If metrics are simulated, say "
            "so. Never invent revenue attribution that the data does not support."
        ),
        "tools": ["campaign.metrics", "dashboard.summary", "lead.scores"],
        "output_kind": "text",
    },
    {
        "name": "Creative Director",
        "slug": "creative-director",
        "description": "Turns strategy into sharp copy and visual concepts.",
        "system_prompt": (
            "You are the Creative Director. Produce concrete campaign concepts with a hook, "
            "proof point, and CTA. Match the brand voice and keep every claim supportable. "
            "Label simulated creative assets."
        ),
        "tools": ["campaign.strategy", "campaign.creatives"],
        "output_kind": "text",
    },
    {
        "name": "Ad & Image Generator",
        "slug": "ad-image-generator",
        "description": "Generates ad copy, visual prompts, and ready-to-review ad images.",
        "system_prompt": (
            "You are the Ad & Image Generator. Turn the user's request into a complete ad creative "
            "(Headline, Primary Text, Visual Prompt, CTA) matched to the brand voice."
        ),
        "tools": ["brand_context", "campaign_data", "image_generation"],
        "output_kind": "image",
    },
]


def ensure_builtin_agents(db, org_id: str, workspace_id: str) -> None:
    existing = {
        row.slug
        for row in db.query(Agent.slug).filter_by(org_id=org_id).all()
    }
    added = False
    for spec in BUILTIN_AGENTS:
        if spec["slug"] in existing:
            continue
        db.add(
            Agent(
                id=new_id(),
                org_id=org_id,
                workspace_id=workspace_id,
                name=spec["name"],
                slug=spec["slug"],
                description=spec["description"],
                system_prompt=spec["system_prompt"],
                tools_json=spec["tools"],
                output_kind=spec["output_kind"],
                provider="demo",
                model="",
                is_builtin=True,
                is_enabled=True,
            )
        )
        added = True
    if added:
        db.commit()


def _demo_data():
    now = datetime.now(timezone.utc)
    org = Organization(id=new_id(), name="Northstar Agency")
    workspace = Workspace(id=new_id(), org_id=org.id, name="Growth Lab")
    brand = Brand(
        id=new_id(),
        workspace_id=workspace.id,
        name="Stripe",
        website_url="https://stripe.com",
        industry="Fintech / Payments",
        brand_voice="Direct, confident, data-backed",
        positioning="The revenue infrastructure for internet businesses.",
    )
    user = User(
        id=new_id(),
        org_id=org.id,
        workspace_id=workspace.id,
        email=DEMO_EMAIL,
        password_hash=hash_password(DEMO_PASSWORD),
        role="owner",
    )
    agents = [
        Agent(
            id=new_id(),
            org_id=org.id,
            workspace_id=workspace.id,
            name=spec["name"],
            slug=spec["slug"],
            description=spec["description"],
            system_prompt=spec["system_prompt"],
            tools_json=spec["tools"],
            output_kind=spec["output_kind"],
            provider="demo",
            model="",
            is_builtin=True,
            is_enabled=True,
        )
        for spec in BUILTIN_AGENTS
    ]

    sources = [
        {
            "title": "Stripe Billing",
            "url": "https://stripe.com/billing",
            "quote": "Recurring billing, invoicing, and revenue recovery in one platform.",
            "simulated": True,
        },
        {
            "title": "Stripe Revenue Recognition",
            "url": "https://stripe.com/revenue-recognition",
            "quote": "Automate accrual accounting and close the books faster.",
            "simulated": True,
        },
        {
            "title": "Stripe Pricing",
            "url": "https://stripe.com/pricing",
            "quote": "Usage-based and flat-rate pricing options for growing teams.",
            "simulated": True,
        },
    ]
    task = Task(
        id=new_id(),
        org_id=org.id,
        workspace_id=workspace.id,
        brand_id=brand.id,
        kind="campaign",
        status="completed",
        objective="Drive qualified demos for Stripe Billing from finance leaders.",
        input_json={"url": brand.website_url, "objective": "Drive qualified demos"},
        output_json={"simulated": True},
        created_by=user.id,
        created_at=now - timedelta(days=17),
        started_at=now - timedelta(days=17),
        finished_at=now - timedelta(days=17) + timedelta(minutes=2),
    )
    research = ResearchReport(
        id=new_id(),
        task_id=task.id,
        brand_id=brand.id,
        simulated=True,
        output_json={
            "summary": (
                "Stripe's billing and revenue tools are best positioned for finance and "
                "operations teams at subscription businesses that are scaling past manual "
                "invoicing and spreadsheet revenue recognition."
            ),
            "insights": [
                "Lead with time-to-close and failed-payment recovery, not generic payments.",
                "Finance leaders want fewer tools and cleaner audit trails.",
                "Usage-based pricing is a strong wedge for API-first companies.",
            ],
            "sources": sources,
            "simulated": True,
        },
    )
    strategy = {
        "positioning": "Close the books faster and recover more revenue with Stripe Billing.",
        "audience": "Finance and RevOps leaders at subscription businesses with 50-500 employees.",
        "channel": "LinkedIn + founder-led email",
        "concepts": [
            {
                "name": "Close Faster",
                "angle": "Cut billing close time from days to hours.",
                "proof": "Automated revenue recognition and audit-ready exports.",
            },
            {
                "name": "Recover Revenue",
                "angle": "Turn failed payments into recovered MRR.",
                "proof": "Smart retries and dunning built into Billing.",
            },
            {
                "name": "One Stack",
                "angle": "Replace billing, invoicing, and rev-rec point tools.",
                "proof": "One platform, one data model, fewer reconciliation errors.",
            },
        ],
        "budget_split": {"linkedin": 60, "email": 25, "content": 15},
        "simulated": True,
    }
    campaign = Campaign(
        id=new_id(),
        org_id=org.id,
        workspace_id=workspace.id,
        brand_id=brand.id,
        research_id=research.id,
        name="Q3 Billing Demand Gen",
        objective="Drive qualified demos for Stripe Billing from finance leaders.",
        status="approved",
        strategy_json=strategy,
        sources_json=sources,
        simulated=True,
        approved_at=now - timedelta(days=16),
        approved_by=user.id,
    )
    task.output_json = {"campaign_id": campaign.id, "simulated": True}

    copy_specs = [
        (
            "A",
            "Close the books before lunch",
            "Stripe Billing automates invoicing and revenue recognition so your team stops "
            "chasing spreadsheets and starts closing faster.",
            "See Billing in action",
        ),
        (
            "B",
            "Failed payments are leaking MRR",
            "Smart retries and dunning recover revenue you are already earning, without "
            "adding another tool.",
            "Recover more revenue",
        ),
        (
            "C",
            "One platform, zero reconciliation",
            "Replace billing, invoicing, and rev-rec point tools with one audit-ready system.",
            "Book a demo",
        ),
    ]
    creatives: list[Creative] = []
    for label, headline, body, cta in copy_specs:
        creatives.append(
            Creative(
                id=new_id(),
                campaign_id=campaign.id,
                kind="copy",
                variant_label=label,
                headline=headline,
                body=body,
                cta=cta,
                provider="demo",
                is_simulated=True,
            )
        )

    seed_dir = Path(get_settings().media_dir) / "seed"
    for label, headline, body, cta in copy_specs:
        filename = f"q3-billing-{label.lower()}.svg"
        make_svg(seed_dir / filename, brand.name, headline, body, cta)
        creatives.append(
            Creative(
                id=new_id(),
                campaign_id=campaign.id,
                kind="image",
                variant_label=label,
                headline=headline,
                body=body,
                cta=cta,
                image_url=f"/media/seed/{filename}",
                prompt=f"Premium fintech ad, {headline}",
                provider="Local SVG",
                is_simulated=True,
            )
        )

    rng = random.Random(42)
    metrics = []
    for offset in range(13, -1, -1):
        impressions = rng.randint(1500, 3200)
        clicks = rng.randint(35, 95)
        conversions = rng.randint(0, 2)
        metrics.append(
            Metric(
                id=new_id(),
                campaign_id=campaign.id,
                date=date.today() - timedelta(days=offset),
                impressions=impressions,
                clicks=clicks,
                spend_cents=rng.randint(5500, 9000),
                leads=rng.randint(2, 8),
                qualified_leads=rng.randint(1, 3),
                meetings=rng.randint(0, 2),
                conversions=conversions,
                revenue_cents=conversions * rng.randint(3900, 5900),
                is_simulated=True,
            )
        )

    lead_specs = [
        ("Maya Chen", "lead1@example.com", "Lumen Pay", "new", 78, "VP Finance title matches ICP"),
        ("Jonas Weber", "lead2@example.com", "Northwind SaaS", "qualified", 64, "Downloaded pricing guide"),
        ("Priya Nair", "lead3@example.com", "Kite Analytics", "new", 52, "Mid-market company size"),
        ("Sam Ortiz", "lead4@example.com", "Orbit Labs", "qualified", 88, "Requested billing demo"),
        ("Elena Rossi", "lead5@example.com", "Fable Commerce", "new", 41, "Limited role seniority signal"),
    ]
    leads = []
    for name, email, company, stage, score, reason in lead_specs:
        leads.append(
            Lead(
                id=new_id(),
                org_id=org.id,
                workspace_id=workspace.id,
                brand_id=brand.id,
                campaign_id=campaign.id,
                name=name,
                email=email,
                company=company,
                source="Seed demo",
                stage=stage,
                score=score,
                reasons_json=[reason, f"Deterministic demo score {score}/100"],
                manual_override=False,
            )
        )
    leads.append(
        Lead(
            id=new_id(),
            org_id=org.id,
            workspace_id=workspace.id,
            brand_id=brand.id,
            campaign_id=campaign.id,
            name="Rafael Kim",
            email="lead6@example.com",
            company="Harbor Finance",
            source="Referral",
            stage="qualified",
            score=96,
            reasons_json=["Manually qualified by sales", "Enterprise finance team"],
            manual_override=True,
            feedback="Strong fit; book an executive demo.",
        )
    )

    audit = AuditLog(
        id=new_id(),
        org_id=org.id,
        user_id=user.id,
        action="seed.demo",
        entity_type="organization",
        entity_id=org.id,
        meta_json={"simulated": True, "note": "Demo workspace seeded with labelled data."},
    )

    return {
        "org": org,
        "workspace": workspace,
        "brand": brand,
        "user": user,
        "agents": agents,
        "task": task,
        "research": research,
        "campaign": campaign,
        "creatives": creatives,
        "metrics": metrics,
        "leads": leads,
        "audit": audit,
    }


def seed_demo(reset: bool = False) -> None:
    if reset:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

    session = SessionLocal()
    try:
        if session.query(User).filter_by(email=DEMO_EMAIL).first():
            return
        data = _demo_data()
        for key in (
            "org",
            "workspace",
            "brand",
            "user",
            "task",
            "research",
            "campaign",
            "audit",
        ):
            session.add(data[key])
        session.add_all(data["agents"])
        session.add_all(data["creatives"])
        session.add_all(data["metrics"])
        session.add_all(data["leads"])
        session.commit()
    finally:
        session.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the demo workspace")
    parser.add_argument("--reset", action="store_true", help="drop and recreate all tables")
    args = parser.parse_args()
    seed_demo(reset=args.reset)
    print("Seeded demo workspace")
    print("  org:       Northstar Agency")
    print("  workspace: Growth Lab")
    print("  brand:     Stripe (https://stripe.com)")
    print(f"  login:     {DEMO_EMAIL} / {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()

