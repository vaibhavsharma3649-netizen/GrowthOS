from pathlib import Path


def test_pipeline_creates_campaign_with_three_copy_and_three_images(client, auth, seeded, wait_task):
    task_id = client.post("/api/tasks", headers=auth, json={
        "brand_id": seeded["brand_id"],
        "objective": "Increase qualified demo bookings",
        "business_url": "https://stripe.com",
    }).json()["id"]
    task = wait_task(client, auth, task_id)
    assert task["status"] == "completed"
    campaign = client.get(f"/api/campaigns/{task['output']['campaign_id']}", headers=auth).json()
    assert campaign["campaign"]["status"] == "draft"
    assert len([c for c in campaign["creatives"] if c["kind"] == "copy"]) == 3
    images = [c for c in campaign["creatives"] if c["kind"] == "image"]
    assert len(images) == 3
    assert all(Path(i["image_url"].replace("/media/", "test_media/")).exists() for i in images)
    scripts = [c for c in campaign["creatives"] if c["kind"] == "script"]
    assert len(scripts) == 1
    script = scripts[0]
    assert script["headline"]
    assert "Hook:" in script["body"]
    assert "Shot list:" in script["body"]
    assert script["cta"]
