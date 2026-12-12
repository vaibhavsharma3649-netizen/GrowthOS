def test_approve_sets_status_audit_and_simulated_metrics(client, auth, draft_campaign, db):
    from app.models import AuditLog, Metric
    r = client.post(f"/api/campaigns/{draft_campaign['id']}/approve", headers=auth, json={"comment": "Ship it"})
    assert r.status_code == 200 and r.json()["status"] == "approved"
    assert db.query(AuditLog).filter_by(action="campaign.approved").count() == 1
    metrics = db.query(Metric).filter_by(campaign_id=draft_campaign["id"]).all()
    assert len(metrics) == 7 and all(m.is_simulated for m in metrics)


def test_second_approval_conflicts(client, auth, draft_campaign):
    client.post(f"/api/campaigns/{draft_campaign['id']}/approve", headers=auth, json={})
    r = client.post(f"/api/campaigns/{draft_campaign['id']}/approve", headers=auth, json={})
    assert r.status_code == 409


def test_reject_requires_comment_and_blocks_approval(client, auth, draft_campaign):
    assert client.post(f"/api/campaigns/{draft_campaign['id']}/reject", headers=auth, json={}).status_code == 422
    r = client.post(f"/api/campaigns/{draft_campaign['id']}/reject", headers=auth, json={"comment": "Off-brand"})
    assert r.json()["status"] == "rejected"
    assert client.post(f"/api/campaigns/{draft_campaign['id']}/approve", headers=auth, json={}).status_code == 409
