from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Brand, Lead, User, Workspace
from app.services.discovery import (
    DiscoveryUnavailable,
    discovery_options,
    import_discovered,
    run_discovery,
)
from app.services.audit import write_audit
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
    notes: str = ""
    lead_source: str = ""
    current_occupation: str = ""
    total_visits: int = 0
    time_on_site: float = 0.0


class LeadPatch(BaseModel):
    stage: str | None = None
    score_override: int | None = Field(default=None, ge=0, le=100)
    feedback: str | None = None


class DiscoveryRequest(BaseModel):
    market: str = ""
    lead_type: str = "web_design"
    business_types: list[str] = []
    max_leads: int = Field(default=10, ge=1, le=100)
    sample: bool = False


class DiscoveryImport(BaseModel):
    leads: list[dict]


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
        "external_id": lead.external_id,
        "company": lead.company,
        "phone": lead.phone,
        "source": lead.source,
        "stage": lead.stage,
        "score": lead.score,
        "reasons": lead.reasons_json,
        "notes": lead.notes,
        "manual_override": lead.manual_override,
        "feedback": lead.feedback,
        "variant": lead.variant,
        "created_at": lead.created_at,
        "updated_at": lead.updated_at,
    }


@router.get("/discovery/options")
def get_discovery_options(user: User = Depends(get_current_user)):
    try:
        return discovery_options()
    except DiscoveryUnavailable as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))


@router.post("/brands/{brand_id}/leads/discover")
async def discover_leads(
    brand_id: str,
    payload: DiscoveryRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _owned_brand(db, brand_id, user.org_id)
    try:
        return await run_in_threadpool(
            run_discovery,
            payload.market,
            payload.lead_type,
            payload.business_types,
            payload.max_leads,
            payload.sample,
        )
    except DiscoveryUnavailable as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc))
    except ValueError as exc:
        detail = str(exc)
        if "MARKETS" in detail:
            detail = "Enter a supported market or city name (for example, Austin TX, Phoenix AZ, or Tampa FL)."
        raise HTTPException(status_code=422, detail=detail)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Lead Engine discovery is temporarily unavailable. Try offline sample.",
        )


@router.post("/brands/{brand_id}/leads/import-discovered")
def import_discovered_leads(
    brand_id: str,
    payload: DiscoveryImport,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = _owned_brand(db, brand_id, user.org_id)
    if not payload.leads:
        raise HTTPException(status_code=422, detail="Select at least one discovered lead.")
    return import_discovered(db, brand, payload.leads)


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
    write_audit(
        db,
        user.org_id,
        user.id,
        "lead.created",
        "lead",
        lead.id,
        {"message": f"Added lead {lead.name or lead.email} (score {lead.score})"},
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
        lead.score = payload.score_override
        lead.manual_override = True
        reasons = [
            reason
            for reason in (lead.reasons_json or [])
            if reason.get("code") != "manual_override"
        ]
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
    write_audit(
        db,
        user.org_id,
        user.id,
        "lead.updated",
        "lead",
        lead.id,
        {
            "message": f"Updated lead {lead.name or lead.email} (stage {lead.stage}, score {lead.score})"
        },
    )
    db.commit()
    db.refresh(lead)
    return _lead_dict(lead)
