def test_score_is_bounded_and_explained():
    from app.services.scoring import LeadScorer

    score, reasons = LeadScorer.default().score({
        "source_score": 0.9, "company_size": 500, "seniority": 2,
        "engagement_count": 6, "has_phone": 1, "budget_signal": 0.8,
    })
    assert 0 <= score <= 100
    assert len(reasons) >= 1
    assert all(r["direction"] in {"positive", "negative"} for r in reasons)
