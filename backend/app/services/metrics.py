import random
from datetime import date, timedelta

from app.models import Metric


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
