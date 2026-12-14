import hashlib
import secrets
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Brand, Lead, Visit
from app.services.leads import EMAIL_RE, DuplicateLead, create_lead, normalize_email

router = APIRouter(prefix="/api/public", tags=["public"])


class PublicLeadCreate(BaseModel):
    name: str = ""
    email: str
    company: str = ""
    phone: str = ""
    message: str = ""
    website: str = ""
    variant: str = "A"
    visitor_id: str = ""


def _public_brand(db: Session, brand_id: str) -> Brand:
    brand = db.get(Brand, brand_id)
    if brand is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
    return brand


@router.get("/brands/{brand_id}")
def get_public_brand(brand_id: str, v: str | None = Query(default=None), visitor_id: str = "", db: Session = Depends(get_db)):
    brand = _public_brand(db, brand_id)
    visitor_id = visitor_id.strip() or hashlib.sha256(secrets.token_urlsafe(18).encode()).hexdigest()
    variant = v if v in {"A", "B"} else ("A" if int(visitor_id[:2], 16) % 2 == 0 else "B")
    if not db.query(Visit).filter_by(brand_id=brand_id, visitor_key=visitor_id).first():
        db.add(Visit(brand_id=brand_id, visitor_key=visitor_id, variant=variant)); db.commit()
    visits = db.query(Visit).filter_by(brand_id=brand_id).all()
    submissions = db.query(Lead).filter_by(brand_id=brand_id).all()
    variants = {}
    for label in ("A", "B"):
        total = sum(1 for row in visits if row.variant == label)
        converted = sum(1 for row in submissions if row.variant == label)
        variants[label] = {"visitors": total, "submissions": converted, "conversion_rate": round(converted / total, 4) if total else 0, "enough_data": total >= 30}
    return {
        "id": brand.id,
        "name": brand.name,
        "industry": brand.industry,
        "website_url": brand.website_url,
        "variant": variant,
        "analytics": {"variants": variants, "next_test": "Collect 30 visitors per variant before calling a winner."},
    }


@router.post("/brands/{brand_id}/leads", status_code=status.HTTP_201_CREATED)
def create_public_lead(
    brand_id: str,
    payload: PublicLeadCreate,
    db: Session = Depends(get_db),
):
    brand = _public_brand(db, brand_id)
    if payload.website.strip():
        return {"ok": True, "duplicate": False}

    email = normalize_email(payload.email)
    if not EMAIL_RE.match(email):
        raise HTTPException(status_code=422, detail="Enter a valid email address.")

    data = {
        "name": payload.name,
        "email": email,
        "company": payload.company,
        "phone": payload.phone,
        "source": "website",
        "notes": payload.message,
        "variant": payload.variant if payload.variant in {"A", "B"} else "A",
    }
    try:
        create_lead(db, brand, data)
    except DuplicateLead:
        return {"ok": True, "duplicate": True}
    db.commit()
    return {"ok": True, "duplicate": False}
