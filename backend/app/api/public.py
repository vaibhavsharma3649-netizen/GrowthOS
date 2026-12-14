from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Brand
from app.services.leads import EMAIL_RE, DuplicateLead, create_lead, normalize_email

router = APIRouter(prefix="/api/public", tags=["public"])


class PublicLeadCreate(BaseModel):
    name: str = ""
    email: str
    company: str = ""
    phone: str = ""
    message: str = ""
    website: str = ""


def _public_brand(db: Session, brand_id: str) -> Brand:
    brand = db.get(Brand, brand_id)
    if brand is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
    return brand


@router.get("/brands/{brand_id}")
def get_public_brand(brand_id: str, db: Session = Depends(get_db)):
    brand = _public_brand(db, brand_id)
    return {
        "id": brand.id,
        "name": brand.name,
        "industry": brand.industry,
        "website_url": brand.website_url,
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
    }
    try:
        create_lead(db, brand, data)
    except DuplicateLead:
        return {"ok": True, "duplicate": True}
    db.commit()
    return {"ok": True, "duplicate": False}
