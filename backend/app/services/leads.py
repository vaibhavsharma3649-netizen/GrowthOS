import csv
import io
import re

from app.models import Lead
from app.services.scoring import score_features

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class DuplicateLead(Exception):
    pass


def normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def derive_source_score(source: str | None) -> float:
    value = (source or "").strip().lower()
    return {
        "referral": 0.9,
        "organic": 0.7,
        "website": 0.7,
        "paid": 0.5,
        "cold": 0.2,
    }.get(value, 0.4)


def _to_int(value, default: int = 0) -> int:
    try:
        return int(float(str(value).strip()))
    except (TypeError, ValueError):
        return default


def _to_float(value, default: float = 0.0) -> float:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return default


def features_for(payload: dict) -> dict:
    phone = (payload.get("phone") or "").strip()
    source_score = payload.get("source_score")
    if source_score is None:
        source_score = derive_source_score(payload.get("source"))
    return {
        "source_score": _to_float(source_score),
        "company_size": _to_int(payload.get("company_size"), 50),
        "seniority": _to_int(payload.get("seniority"), 0),
        "engagement_count": _to_int(payload.get("engagement_count"), 0),
        "has_phone": 1 if phone else _to_int(payload.get("has_phone"), 0),
        "budget_signal": _to_float(payload.get("budget_signal"), 0.0),
    }


def _existing_lead(db, brand, email: str, external_id: str, name: str, phone: str):
    query = db.query(Lead).filter_by(brand_id=brand.id)
    if external_id:
        found = query.filter(Lead.external_id == external_id).first()
        if found:
            return found
    if email:
        return query.filter(Lead.email == email).first()
    if name and phone:
        return query.filter(Lead.name == name, Lead.phone == phone).first()
    return None


def create_lead(db, brand, payload: dict) -> Lead:
    email = normalize_email(payload.get("email", ""))
    external_id = (payload.get("external_id") or "").strip()
    name = (payload.get("name") or "").strip()
    phone = (payload.get("phone") or "").strip()
    if _existing_lead(db, brand, email, external_id, name, phone):
        raise DuplicateLead(email or external_id or name)
    features = features_for(payload)
    scoring_score, scoring_reasons = score_features(features)
    if payload.get("score") is None:
        score = scoring_score
        reasons = scoring_reasons
    else:
        score = max(0, min(100, _to_int(payload.get("score"), scoring_score)))
        reasons = payload.get("reasons") if isinstance(payload.get("reasons"), list) else scoring_reasons
    lead = Lead(
        org_id=payload.get("org_id") or _org_id(db, brand),
        workspace_id=brand.workspace_id,
        brand_id=brand.id,
        campaign_id=payload.get("campaign_id") or None,
        name=name,
        email=email,
        external_id=external_id,
        company=(payload.get("company") or "").strip(),
        phone=(payload.get("phone") or "").strip(),
        source=(payload.get("source") or "manual").strip(),
        stage=(payload.get("stage") or "new").strip(),
        score=score,
        reasons_json=reasons,
        notes=(payload.get("notes") or "").strip(),
        manual_override=False,
        feedback=(payload.get("feedback") or "").strip(),
    )
    db.add(lead)
    db.flush()
    return lead


def _org_id(db, brand) -> str:
    from app.models import Workspace

    workspace = db.get(Workspace, brand.workspace_id)
    return workspace.org_id


def import_csv(db, brand, file_bytes: bytes) -> dict:
    text = file_bytes.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    result = {"imported": 0, "duplicates": 0, "errors": []}
    for row_number, row in enumerate(reader, start=2):
        email = normalize_email(row.get("email", ""))
        if not EMAIL_RE.match(email):
            result["errors"].append(
                {"row": row_number, "message": f"invalid email: {row.get('email', '')!r}"}
            )
            continue
        payload = {
            "name": row.get("name", ""),
            "email": email,
            "company": row.get("company", ""),
            "phone": row.get("phone", ""),
            "source": row.get("source", ""),
            "company_size": row.get("company_size", ""),
            "seniority": row.get("seniority", ""),
            "engagement_count": row.get("engagement_count", ""),
            "has_phone": row.get("has_phone", ""),
            "budget_signal": row.get("budget_signal", ""),
        }
        try:
            create_lead(db, brand, payload)
            result["imported"] += 1
        except DuplicateLead:
            result["duplicates"] += 1
        except Exception as exc:
            result["errors"].append({"row": row_number, "message": str(exc)})
    db.commit()
    return result
