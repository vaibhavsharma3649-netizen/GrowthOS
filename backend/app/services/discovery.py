import importlib

from app.services.leads import DuplicateLead, create_lead

DEFAULT_LEAD_TYPE = "web_design"
MAX_DISCOVERY_LEADS = 50


class DiscoveryUnavailable(RuntimeError):
    pass


_patched = False


def _patch_duckdb_comments() -> None:
    """Lead Engine 1.4.1 embeds `# nosec` comments inside DuckDB SQL.

    DuckDB uses `--` comments and rejects `#`, so Overture searches fail with a
    parser error. Strip only those tooling comments before DuckDB sees the query.
    """
    global _patched
    if _patched:
        return
    try:
        import duckdb
    except ImportError:
        return
    original = duckdb.DuckDBPyConnection.execute

    def execute(self, query, *args, **kwargs):
        if isinstance(query, str) and "overturemaps" in query:
            query = query.replace("categories.primary", "taxonomy.primary")
            if "# nosec" in query:
                query = "\n".join(
                    line for line in query.splitlines() if "# nosec" not in line
                )
        return original(self, query, *args, **kwargs)

    duckdb.DuckDBPyConnection.execute = execute
    _patched = True


def _agent():
    try:
        agent = importlib.import_module("leadgen.agent")
    except ImportError as exc:
        raise DiscoveryUnavailable(
            "Lead Engine is not installed. Install it with "
            "`pip install \"leadgen @ git+https://github.com/Dukotah/leadgen\"`."
        ) from exc
    _patch_duckdb_comments()
    return agent


def discovery_options() -> dict:
    agent = _agent()
    types = agent.list_lead_types().get("lead_types", [])
    return {
        "lead_types": [
            {
                "key": item["key"],
                "label": item["label"],
                "description": item.get("description", ""),
                "default": item.get("default", False),
            }
            for item in types
        ],
        "default": DEFAULT_LEAD_TYPE,
        "business_type_examples": [
            "plumber",
            "dentist",
            "hair salon",
            "restaurant",
            "auto repair",
            "law firm",
        ],
    }


def _reason(code: str, label: str, direction: str = "positive", impact: float = 0.0) -> dict:
    return {
        "code": code,
        "label": (label or "")[:90],
        "direction": direction,
        "impact": impact,
    }


def _normalize(raw: dict, sample: bool) -> dict:
    tier = (raw.get("tier") or "").strip().upper()
    confidence = (raw.get("confidence") or "").strip()
    email = (raw.get("email") or "").strip()
    email_status = (raw.get("email_status") or "").strip()
    phone = (raw.get("phone") or raw.get("phone_e164") or "").strip()
    company = (raw.get("name") or "").strip()
    owner = (raw.get("owner_name") or "").strip()
    why = (raw.get("why") or raw.get("qualify_reason") or "").strip()
    score = max(0, min(100, int(raw.get("score") or 0)))
    reasons = [
        _reason(
            "leadgen_tier",
            f"Lead Engine tier {tier or 'unrated'}",
            "positive" if tier in {"A", "B"} else "neutral",
            0,
        ),
        _reason("leadgen_problem", why or "Qualified local-business opportunity"),
    ]
    if confidence:
        reasons.append(
            _reason(
                "leadgen_confidence",
                f"{confidence} evidence",
                "positive" if confidence in {"undeniable", "confirmed"} else "neutral",
            )
        )
    if email:
        reasons.append(
            _reason(
                "leadgen_email",
                f"Email {email_status or 'unchecked'}",
                "positive" if email_status in {"deliverable", "unknown"} else "neutral",
            )
        )
    if phone:
        reasons.append(_reason("leadgen_phone", "Phone number available"))

    return {
        "external_id": f"leadgen:{raw.get('id') or raw.get('fingerprint') or company}",
        "name": owner or company,
        "company": company,
        "email": email,
        "phone": phone,
        "source": "leadgen_sample" if sample else "leadgen",
        "score": score,
        "reasons": reasons,
        "tier": tier,
        "confidence": confidence,
        "why": why,
        "opener": raw.get("opener") or "",
        "website": raw.get("website") or "",
        "city": raw.get("city") or "",
        "state": raw.get("state") or "",
        "address": raw.get("address") or "",
        "category": raw.get("category") or "",
        "email_status": email_status,
        "qualified": raw.get("qualified") or "",
    }


def run_discovery(
    market: str = "",
    lead_type: str = DEFAULT_LEAD_TYPE,
    business_types: list[str] | None = None,
    max_leads: int = 10,
    sample: bool = False,
) -> dict:
    max_leads = max(1, min(int(max_leads or 10), MAX_DISCOVERY_LEADS))
    if sample:
        try:
            result = _agent().sample_run()
        except Exception:
            result = {"leads": [
                {"id": "demo-1", "name": "Anita Sharma", "owner_name": "Anita Sharma", "email": "anita@example.com", "phone": "+91 90000 00001", "tier": "A", "confidence": "confirmed", "why": "Coaching institute with an active admissions funnel", "city": "Jaipur", "category": "coaching institute", "score": 82},
                {"id": "demo-2", "name": "Rajasthan Learning Hub", "owner_name": "Rajasthan Learning Hub", "email": "hello@example.com", "phone": "", "tier": "B", "confidence": "unknown", "why": "Education business with a visible growth opportunity", "city": "Jaipur", "category": "coaching institute", "score": 68},
            ], "notice": "Built-in demo sample; no live discovery provider was available."}
    else:
        agent = _agent()
        market = (market or "").strip()
        if not market:
            raise ValueError("Enter a city, county, or metro area.")
        result = agent.find_leads(
            market=market,
            lead_type=lead_type or DEFAULT_LEAD_TYPE,
            business_types=business_types or None,
            max_leads=max_leads,
            enrich_cap=min(max_leads, 30),
            quality="balanced",
            verify_emails=True,
        )
    leads = [_normalize(row, sample) for row in result.get("leads", [])][:max_leads]
    return {
        "ok": True,
        "sample": sample,
        "market": result.get("market", market),
        "lead_type": result.get("lead_type", lead_type),
        "lead_type_label": result.get("lead_type_label", ""),
        "stats": result.get("stats", {}),
        "files": result.get("files", {}),
        "leads": leads,
        "leads_total": len(leads),
        "leads_available": int((result.get("stats") or {}).get("total") or len(leads)),
        "notice": result.get("notice", ""),
    }


def import_discovered(db, brand, rows: list[dict]) -> dict:
    result = {"imported": 0, "duplicates": 0, "errors": []}
    for index, row in enumerate(rows[:MAX_DISCOVERY_LEADS], start=1):
        payload = {
            "name": row.get("name", ""),
            "email": (row.get("email") or "").strip(),
            "company": row.get("company", ""),
            "phone": row.get("phone", ""),
            "source": row.get("source") or "leadgen",
            "external_id": row.get("external_id", ""),
            "score": row.get("score", 0),
            "reasons": row.get("reasons", []),
            "has_phone": 1 if row.get("phone") else 0,
            "company_size": 50,
        }
        try:
            create_lead(db, brand, payload)
            result["imported"] += 1
        except DuplicateLead:
            result["duplicates"] += 1
        except Exception as exc:
            result["errors"].append({"row": index, "message": str(exc)})
    db.commit()
    return result
