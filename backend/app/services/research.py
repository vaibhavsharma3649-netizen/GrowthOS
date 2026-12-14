from datetime import datetime, timezone

import httpx
from bs4 import BeautifulSoup

from app.services.integrations import tavily_search
from app.services.llm.factory import get_llm
from app.services.llm.prompts import RESEARCH_SYSTEM
from app.services.llm.schemas import ResearchOutput, Source


def fetch_page(url: str, timeout: float = 8.0) -> dict:
    result = {
        "ok": False,
        "url": url,
        "title": "",
        "description": "",
        "headings": [],
        "text": "",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "error": "",
    }
    try:
        response = httpx.get(
            url,
            timeout=timeout,
            follow_redirects=True,
            headers={"User-Agent": "Mozilla/5.0 (compatible; SVCResearchBot/1.0)"},
        )
        result["ok"] = response.status_code < 400
        if not result["ok"]:
            result["error"] = f"HTTP {response.status_code}"
            return result
        soup = BeautifulSoup(response.text, "html.parser")
        if soup.title and soup.title.string:
            result["title"] = soup.title.string.strip()
        description = soup.find("meta", attrs={"name": "description"})
        if description and description.get("content"):
            result["description"] = description["content"].strip()
        result["headings"] = [
            heading.get_text(" ", strip=True)
            for heading in soup.find_all(["h1", "h2"])[:20]
        ]
        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()
        text = " ".join(soup.get_text(" ", strip=True).split())
        result["text"] = text[:8000]
    except Exception as exc:
        result["error"] = str(exc)
    return result


async def run_research(db, brand, objective: str, business_url: str | None = None, task=None):
    from app.models import ResearchReport, Workspace

    url = (business_url or brand.website_url or "").strip()
    page = fetch_page(url) if url else {"ok": False, "error": "no url"}
    workspace = db.get(Workspace, brand.workspace_id)
    tavily = await tavily_search(
        db,
        workspace.org_id,
        f"{brand.name} competitors, market trends, and customer pain points in {brand.industry}",
        max_results=6,
    )
    context = {
        "brand_name": brand.name,
        "industry": brand.industry,
        "objective": objective,
        "url": url if page.get("ok") else "",
        "business_url": url,
        "title": page.get("title", ""),
        "excerpt": page.get("description") or (page.get("text", "")[:400]),
        "fetched_at": page.get("fetched_at", ""),
        "tavily_results": tavily.get("results", []),
    }
    provider = get_llm(db, workspace.org_id, "research")
    report = await provider.generate_structured(
        RESEARCH_SYSTEM,
        f"Profile {brand.name} for this objective: {objective}",
        ResearchOutput,
        "research",
        context,
    )
    if not page.get("ok"):
        report.sources = [
            Source(
                url=url,
                title=brand.name,
                excerpt=f"Live fetch failed ({page.get('error', 'unknown')}); using labelled fixture.",
                kind="hypothesis",
            ),
            *report.sources,
        ]
    if tavily.get("ok"):
        seen_urls = {source.url for source in report.sources}
        for item in tavily.get("results", []):
            if item["url"] in seen_urls:
                continue
            report.sources.append(
                Source(
                    url=item["url"],
                    title=item.get("title", ""),
                    excerpt=item.get("content", ""),
                    kind="tavily",
                )
            )
    simulated = bool(report.simulated or not page.get("ok"))
    record = ResearchReport(
        task_id=task.id if task is not None else None,
        brand_id=brand.id,
        output_json=report.model_dump(),
        simulated=simulated,
    )
    db.add(record)
    db.flush()
    return record
