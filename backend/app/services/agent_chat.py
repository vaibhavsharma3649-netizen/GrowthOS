import asyncio
import re
from datetime import datetime, timezone

from app.models import (
    Agent,
    Campaign,
    Conversation,
    Lead,
    Message,
    Metric,
)
from app.services.llm.factory import get_llm
from app.services.research import fetch_page

URL_RE = re.compile(r"https?://\S+")


def _brand_campaigns(db, brand):
    return db.query(Campaign).filter_by(brand_id=brand.id).all()


def _finance_numbers(db, brand) -> dict:
    campaigns = _brand_campaigns(db, brand)
    ids = [campaign.id for campaign in campaigns]
    rows = db.query(Metric).filter(Metric.campaign_id.in_(ids)).all() if ids else []
    spend = sum(row.spend_cents for row in rows) / 100.0
    revenue = sum(row.revenue_cents for row in rows) / 100.0
    leads = sum(row.leads for row in rows)
    qualified = sum(row.qualified_leads for row in rows)
    cpl = round(spend / leads, 2) if leads else 0.0
    roi = round((revenue - spend) / spend, 2) if spend else 0.0
    return {
        "spend": spend,
        "revenue": revenue,
        "leads": leads,
        "qualified_leads": qualified,
        "cpl": cpl,
        "roi": roi,
    }


def build_context(db, agent, brand, message: str) -> tuple[str, list[dict], list[dict]]:
    tools = list(agent.tools_json or [])
    lines: list[str] = []
    tool_calls: list[dict] = []
    citations: list[dict] = []

    if "brand_context" in tools and brand is not None:
        lines.append(
            f"Brand: {brand.name}; industry: {brand.industry}; voice: {brand.brand_voice}."
        )
        tool_calls.append({"name": "brand_context", "summary": f"Loaded {brand.name} profile"})

    numbers = None
    if "campaign_data" in tools and brand is not None:
        numbers = _finance_numbers(db, brand)
        lines.append(
            "Campaign data (simulated, from the workspace): "
            f"spend ${numbers['spend']:.2f}, revenue ${numbers['revenue']:.2f}, "
            f"leads {numbers['leads']}, qualified {numbers['qualified_leads']}, "
            f"CPL ${numbers['cpl']:.2f}, ROI {numbers['roi']:.2f}."
        )
        tool_calls.append({"name": "campaign_data", "summary": "Aggregated campaign totals"})

    if "lead_data" in tools and brand is not None:
        stages: dict[str, int] = {}
        for lead in db.query(Lead).filter_by(brand_id=brand.id).all():
            stages[lead.stage] = stages.get(lead.stage, 0) + 1
        stage_text = ", ".join(f"{stage}: {count}" for stage, count in sorted(stages.items()))
        lines.append(f"Lead pipeline (simulated): {stage_text or 'no leads yet'}.")
        tool_calls.append({"name": "lead_data", "summary": "Counted leads by stage"})

    if "calculator" in tools and numbers is not None:
        tool_calls.append({"name": "calculator", "summary": "Computed CPL and ROI from DB totals"})

    if "web_research" in tools:
        match = URL_RE.search(message)
        if match:
            page = fetch_page(match.group(0))
            if page.get("ok"):
                excerpt = page.get("description") or page.get("text", "")[:300]
                lines.append(f"Fetched {page['url']}: {excerpt}")
                citations.append({"url": page["url"], "title": page.get("title", "")})
            tool_calls.append({"name": "web_research", "summary": f"Fetched {match.group(0)}"})

    return "\n".join(lines) or "No workspace tools were enabled for this agent.", tool_calls, citations


def _finance_answer(numbers: dict, brand) -> str:
    return (
        "Finance view from the current workspace (simulated demo metrics):\n"
        f"- Spend: ${numbers['spend']:.2f}\n"
        f"- Revenue: ${numbers['revenue']:.2f}\n"
        f"- Leads: {numbers['leads']} ({numbers['qualified_leads']} qualified)\n"
        f"- CPL: ${numbers['cpl']:.2f} (spend / leads)\n"
        f"- ROI: {numbers['roi']:.2f} ((revenue - spend) / spend)\n"
        "Decision rule: hold or cut spend where CPL is above the blended average and "
        "qualified-lead share is low; scale the concept with the best payback. "
        f"These figures come from seeded data for {getattr(brand, 'name', 'this brand')}."
    )


def chat_with_agent(
    db,
    agent: Agent,
    user,
    brand,
    message: str,
    conversation_id: str | None = None,
) -> dict:
    conversation = None
    if conversation_id:
        conversation = (
            db.query(Conversation)
            .filter_by(id=conversation_id, org_id=user.org_id, agent_id=agent.id)
            .first()
        )
    if conversation is None:
        conversation = Conversation(
            org_id=user.org_id,
            workspace_id=agent.workspace_id,
            agent_id=agent.id,
            title=message[:60],
            created_by=user.id,
        )
        db.add(conversation)
        db.flush()

    history = (
        db.query(Message)
        .filter_by(conversation_id=conversation.id)
        .order_by(Message.created_at)
        .limit(20)
        .all()
    )
    context_text, tool_calls, citations = build_context(db, agent, brand, message)
    history_messages = [
        {"role": row.role, "content": row.content}
        for row in history
        if row.role in {"user", "assistant"}
    ]

    system = (
        f"{agent.system_prompt}\n\nWorkspace context:\n{context_text}\n"
        "Use only these numbers; label simulated data. Be concise and practical."
    )

    numbers = _finance_numbers(db, brand) if brand is not None else None
    provider = get_llm()
    reply = ""
    if "cfo" in agent.slug.lower() and numbers is not None:
        reply = _finance_answer(numbers, brand)
    else:
        try:
            reply = asyncio.run(
                provider.chat(system, history_messages + [{"role": "user", "content": message}])
            )
        except Exception:
            reply = (
                "Demo answer (simulated):\n"
                f"- Request: {message[:200]}\n"
                f"- Context: {context_text}\n"
                "- Next step: define the audience, the measurable outcome, and the smallest test."
            )
    if numbers is not None and "cfo" not in agent.slug.lower():
        reply += (
            f"\n\nWorkspace numbers (simulated): CPL ${numbers['cpl']:.2f}, "
            f"ROI {numbers['roi']:.2f}, qualified leads {numbers['qualified_leads']}."
        )

    user_row = Message(conversation_id=conversation.id, role="user", content=message)
    assistant_row = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=reply,
        tool_calls_json=tool_calls,
        citations_json=citations,
    )
    db.add(user_row)
    db.add(assistant_row)
    conversation.title = conversation.title or message[:60]
    db.commit()
    db.refresh(assistant_row)
    return {
        "conversation_id": conversation.id,
        "message": {
            "id": assistant_row.id,
            "role": assistant_row.role,
            "content": assistant_row.content,
            "tool_calls": assistant_row.tool_calls_json,
            "citations": assistant_row.citations_json,
            "created_at": assistant_row.created_at,
        },
    }
