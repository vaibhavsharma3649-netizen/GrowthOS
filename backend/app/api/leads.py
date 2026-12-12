from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Brand, Lead, User, Workspace
from app.services.leads import DuplicateLead, create_lead, import_csv

router = APIRouter(prefix="/api", tags=["leads"])


class LeadCreate(BaseModel):
    brand_id: str
    name: str = ""
    email: str
    company: str = ""
    phone: str = ""
    source: str = "manual"
    company_size: int = 0
    seniority: int = 0
    engagement_count: int = 0
    has_phone: int = 0
    budget_signal: float = 0.0
    campaign_id: str | None = None
    stage: str = "new"


class LeadPatch(BaseModel):
    stage: str | None = None
    score_override: int | None = None
    feedback: str | None = None


def _owned_brand(db: Session, brand_id: str, org_id: str) -> Brand:
    brand = (
        db.query(Brand)
        .join(Workspace, Brand.workspace_id == Workspace.id)
        .filter(Brand.id == brand_id, Workspace.org_id == org_id)
        .first()
    )
    if brand is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
    return brand


def _lead_dict(lead: Lead) -> dict:
    return {
        "id": lead.id,
        "org_id": lead.org_id,
        "workspace_id": lead.workspace_id,
        "brand_id": lead.brand_id,
        "campaign_id": lead.campaign_id,
        "name": lead.name,
        "email": lead.email,
        "company": lead.company,
        "phone": lead.phone,
        "source": lead.source,
        "stage": lead.stage,
        "score": lead.score,
        "reasons": lead.reasons_json,
        "manual_override": lead.manual_override,
        "feedback": lead.feedback,
        "created_at": lead.created_at,
        "updated_at": lead.updated_at,
    }


@router.post("/brands/{brand_id}/leads/import")
async def import_leads(
    brand_id: str,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = _owned_brand(db, brand_id, user.org_id)
    content = await file.read()
    return import_csv(db, brand, content)


@router.post("/leads", status_code=status.HTTP_201_CREATED)
def add_lead(
    payload: LeadCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = _owned_brand(db, payload.brand_id, user.org_id)
    data = payload.model_dump()
    data["org_id"] = user.org_id
    try:
        lead = create_lead(db, brand, data)
    except DuplicateLead:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Lead email already exists for brand"
        )
    db.commit()
    db.refresh(lead)
    return _lead_dict(lead)


@router.get("/leads")
def list_leads(
    brand_id: str | None = None,
    stage: str | None = None,
    q: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Lead)
        .join(Workspace, Lead.workspace_id == Workspace.id)
        .filter(Workspace.org_id == user.org_id)
    )
    if brand_id:
        query = query.filter(Lead.brand_id == brand_id)
    if stage:
        query = query.filter(Lead.stage == stage)
    if q:
        like = f"%{q}%"
        query = query.filter(
            or_(Lead.name.ilike(like), Lead.email.ilike(like), Lead.company.ilike(like))
        )
    leads = query.order_by(Lead.score.desc(), Lead.created_at.desc()).all()
    return [_lead_dict(lead) for lead in leads]


@router.get("/leads/{lead_id}")
def get_lead(
    lead_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lead = (
        db.query(Lead)
        .join(Workspace, Lead.workspace_id == Workspace.id)
        .filter(Lead.id == lead_id, Workspace.org_id == user.org_id)
        .first()
    )
    if lead is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return _lead_dict(lead)


@router.patch("/leads/{lead_id}")
def update_lead(
    lead_id: str,
    payload: LeadPatch,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    lead = (
        db.query(Lead)
        .join(Workspace, Lead.workspace_id == Workspace.id)
        .filter(Lead.id == lead_id, Workspace.org_id == user.org_id)
        .first()
    )
    if lead is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    if payload.score_override is not None:
        lead.score = max(0, min(100, payload.score_override))
        lead.manual_override = True
        reasons = list(lead.reasons_json or [])
        reasons.append(
            {
                "code": "manual_override",
                "label": "Manual override",
                "direction": "positive" if lead.score >= 50 else "negative",
                "impact": 0.0,
            }
        )
        lead.reasons_json = reasons
    if payload.stage is not None:
        lead.stage = payload.stage
    if payload.feedback is not None:
        lead.feedback = payload.feedback
    db.commit()
    db.refresh(lead)
    return _lead_dict(lead)
