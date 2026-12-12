import os
import shutil
import time
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_svc.db"
os.environ["LLM_PROVIDER"] = "demo"
os.environ["IMAGE_PROVIDER"] = "svg"
os.environ["MEDIA_DIR"] = "test_media"

import pytest
from fastapi.testclient import TestClient

from app.db import Base, SessionLocal, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    shutil.rmtree(Path("test_media"), ignore_errors=True)
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def seeded(client):
    from app.seed import seed_demo
    from app.models import Brand, Campaign, Lead, Metric

    seed_demo(reset=True)
    token = client.post("/api/auth/login", json={
        "email": "demo@svc.local", "password": "demo1234",
    }).json()["access_token"]
    session = SessionLocal()
    brand = session.query(Brand).filter_by(name="Stripe").one()
    campaign = session.query(Campaign).filter_by(brand_id=brand.id, status="approved").one()
    metrics = session.query(Metric).filter_by(campaign_id=campaign.id).all()
    leads = session.query(Lead).filter_by(brand_id=brand.id).all()
    result = {
        "auth": {"Authorization": f"Bearer {token}"},
        "brand_id": brand.id,
        "workspace_id": brand.workspace_id,
        "campaign_id": campaign.id,
        "metrics": {
            "impressions": sum(m.impressions for m in metrics),
            "clicks": sum(m.clicks for m in metrics),
        },
        "leads": [{"id": lead.id, "score": lead.score} for lead in leads],
    }
    session.close()
    return result


@pytest.fixture()
def auth(seeded):
    return seeded["auth"]


@pytest.fixture()
def other_auth(client, seeded):
    r = client.post("/api/orgs", json={
        "name": "Other Agency", "email": "other@svc.local",
        "password": "secret123", "workspace_name": "Other Lab",
    })
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture()
def wait_task():
    def _wait(client, headers, task_id, attempts=30):
        body = {}
        for _ in range(attempts):
            body = client.get(f"/api/tasks/{task_id}", headers=headers).json()
            if body["status"] in {"completed", "failed", "cancelled"}:
                return body
            time.sleep(0.2)
        raise AssertionError(f"task {task_id} did not finish: {body.get('status')}")
    return _wait


@pytest.fixture()
def draft_campaign(client, seeded, wait_task):
    task_id = client.post("/api/tasks", headers=seeded["auth"], json={
        "brand_id": seeded["brand_id"],
        "objective": "Increase qualified demo bookings",
        "business_url": "https://stripe.com",
    }).json()["id"]
    task = wait_task(client, seeded["auth"], task_id)
    body = client.get(f"/api/campaigns/{task['output']['campaign_id']}",
                      headers=seeded["auth"]).json()
    return body["campaign"]
