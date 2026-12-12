import random
from datetime import date, timedelta

from app.models import Campaign, Lead, Metric


def seed_metrics(db, campaign_id: str, days: int = 7) -> list[Metric]:
    existing = db.query(Metric).filter_by(campaign_id=campaign_id).all()
    if existing:
        return existing
    rng = random.Random(campaign_id)
    rows: list[Metric] = []
    for offset in range(days - 1, -1, -1):
        impressions = rng.randint(1200, 2900)
        clicks = rng.randint(28, 80)
        conversions = rng.randint(0, 2)
        row = Metric(
            campaign_id=campaign_id,
            date=date.today() - timedelta(days=offset),
            impressions=impressions,
            clicks=clicks,
            spend_cents=rng.randint(5000, 8500),
            leads=rng.randint(2, 7),
            qualified_leads=rng.randint(1, 3),
            meetings=rng.randint(0, 2),
            conversions=conversions,
            revenue_cents=conversions * rng.randint(3900, 5900),
            is_simulated=True,
        )
        db.add(row)
        rows.append(row)
    db.flush()
    return rows


def _ctr(clicks: int, impressions: int) -> float:
    return round(clicks / impressions, 4) if impressions else 0.0


def dashboard_for_brand(db, brand) -> dict:
    campaigns = db.query(Campaign).filter_by(brand_id=brand.id).all()
    campaign_by_id = {campaign.id: campaign for campaign in campaigns}
    metrics = (
        db.query(Metric)
        .filter(Metric.campaign_id.in_(list(campaign_by_id)))
        .all()
        if campaign_by_id
        else []
    )

    totals = {
        "impressions": sum(row.impressions for row in metrics),
        "clicks": sum(row.clicks for row in metrics),
        "spend": round(sum(row.spend_cents for row in metrics) / 100.0, 2),
        "ctr": 0.0,
        "leads": sum(row.leads for row in metrics),
        "qualified_leads": sum(row.qualified_leads for row in metrics),
        "meetings": sum(row.meetings for row in metrics),
        "conversions": sum(row.conversions for row in metrics),
        "revenue": round(sum(row.revenue_cents for row in metrics) / 100.0, 2),
    }
    totals["ctr"] = _ctr(totals["clicks"], totals["impressions"])

    campaign_rows = []
    for campaign in campaigns:
        rows = [row for row in metrics if row.campaign_id == campaign.id]
        impressions = sum(row.impressions for row in rows)
        clicks = sum(row.clicks for row in rows)
        campaign_rows.append(
            {
                "id": campaign.id,
                "name": campaign.name,
                "status": campaign.status,
                "impressions": impressions,
                "clicks": clicks,
                "spend": round(sum(row.spend_cents for row in rows) / 100.0, 2),
                "leads": sum(row.leads for row in rows),
                "ctr": _ctr(clicks, impressions),
            }
        )

    leads_by_stage: dict[str, int] = {}
    for lead in db.query(Lead).filter_by(brand_id=brand.id).all():
        leads_by_stage[lead.stage] = leads_by_stage.get(lead.stage, 0) + 1

    buckets = {"0-20": 0, "21-40": 0, "41-60": 0, "61-80": 0, "81-100": 0}
    for lead in db.query(Lead).filter_by(brand_id=brand.id).all():
        if lead.score <= 20:
            buckets["0-20"] += 1
        elif lead.score <= 40:
            buckets["21-40"] += 1
        elif lead.score <= 60:
            buckets["41-60"] += 1
        elif lead.score <= 80:
            buckets["61-80"] += 1
        else:
            buckets["81-100"] += 1

    latest = max((row.updated_at for row in metrics), default=None)
    return {
        "totals": totals,
        "campaigns": campaign_rows,
        "leads_by_stage": leads_by_stage,
        "score_buckets": buckets,
        "latest_metric_at": latest,
        "simulated": any(row.is_simulated for row in metrics),
    }
