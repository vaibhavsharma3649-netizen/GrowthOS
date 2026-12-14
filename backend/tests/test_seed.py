def test_seed_is_idempotent_and_creates_demo_data(client, db):
    from app.seed import seed_demo
    from app.models import Organization, Agent, Campaign, Creative, Lead, Metric

    seed_demo(reset=True)
    seed_demo(reset=False)
    assert db.query(Organization).count() == 1
    assert db.query(Agent).filter_by(is_builtin=True).count() == 4
    campaign = db.query(Campaign).filter_by(status="approved").one()
    assert db.query(Creative).filter_by(campaign_id=campaign.id).count() == 6
    assert db.query(Lead).filter_by(brand_id=campaign.brand_id).count() == 6
    assert db.query(Metric).filter_by(campaign_id=campaign.id).count() == 14
