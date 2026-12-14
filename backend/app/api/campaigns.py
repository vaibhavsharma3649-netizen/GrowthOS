from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import (
    Approval,
    Campaign,
    Creative,
    ResearchReport,
    User,
    Workspace,
)
from app.services.audit import write_audit
from app.services.metrics import seed_metrics

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


class ApprovalRequest(BaseModel):
    comment: str = ""


class RejectRequest(BaseModel):
    comment: str


def _campaign_dict(campaign: Campaign) -> dict:
    return {
        "id": campaign.id,
        "org_id": campaign.org_id,
        "workspace_id": campaign.workspace_id,
        "brand_id": campaign.brand_id,
        "research_id": campaign.research_id,
        "name": campaign.name,
        "objective": campaign.objective,
        "status": campaign.status,
        "simulated": campaign.simulated,
        "sources": campaign.sources_json,
        "created_at": campaign.created_at,
        "approved_at": campaign.approved_at,
        "approved_by": campaign.approved_by,
    }


def _scoped_campaign(db: Session, campaign_id: str, org_id: str) -> Campaign:
    campaign = (
        db.query(Campaign)
        .join(Workspace, Campaign.workspace_id == Workspace.id)
        .filter(Campaign.id == campaign_id, Workspace.org_id == org_id)
        .first()
    )
    if campaign is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Campaign not found")
    return campaign


@router.get("")
def list_campaigns(
    brand_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Campaign)
        .join(Workspace, Campaign.workspace_id == Workspace.id)
        .filter(Workspace.org_id == user.org_id)
    )
    if brand_id:
        query = query.filter(Campaign.brand_id == brand_id)
    campaigns = query.order_by(Campaign.created_at.desc()).all()
    return [_campaign_dict(campaign) for campaign in campaigns]


@router.get("/{campaign_id}")
def get_campaign(
    campaign_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    campaign = _scoped_campaign(db, campaign_id, user.org_id)
    research = db.get(ResearchReport, campaign.research_id) if campaign.research_id else None
    creatives = (
        db.query(Creative)
        .filter_by(campaign_id=campaign.id)
        .order_by(Creative.kind, Creative.variant_label)
        .all()
    )
    approvals = (
        db.query(Approval)
        .filter_by(campaign_id=campaign.id)
        .order_by(Approval.created_at.desc())
        .all()
    )
    return {
        "campaign": _campaign_dict(campaign),
        "strategy": campaign.strategy_json,
        "research": {
            "id": research.id,
            "simulated": research.simulated,
            **research.output_json,
        }
        if research
        else None,
        "creatives": [
            {
                "id": creative.id,
                "campaign_id": creative.campaign_id,
                "kind": creative.kind,
                "variant_label": creative.variant_label,
                "headline": creative.headline,
                "body": creative.body,
                "cta": creative.cta,
                "image_url": creative.image_url,
                "prompt": creative.prompt,
                "provider": creative.provider,
                "is_simulated": creative.is_simulated,
                "created_at": creative.created_at,
            }
            for creative in creatives
        ],
        "approvals": [
            {
                "id": approval.id,
                "decision": approval.decision,
                "comment": approval.comment,
                "user_id": approval.user_id,
                "created_at": approval.created_at,
            }
            for approval in approvals
        ],
    }


@router.post("/{campaign_id}/approve")
def approve_campaign(
    campaign_id: str,
    payload: ApprovalRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    campaign = _scoped_campaign(db, campaign_id, user.org_id)
    if campaign.status != "draft":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Campaign is not awaiting approval"
        )
    campaign.status = "approved"
    campaign.approved_at = datetime.now(timezone.utc)
    campaign.approved_by = user.id
    db.add(
        Approval(
            campaign_id=campaign.id,
            decision="approved",
            comment=payload.comment,
            user_id=user.id,
        )
    )
    write_audit(
        db,
        user.org_id,
        user.id,
        "campaign.approved",
        "campaign",
        campaign.id,
        {
            "campaign_name": campaign.name,
            "message": f"Approved campaign '{campaign.name}'",
            "comment": payload.comment,
            "simulated_metrics": True,
        },
    )
    seed_metrics(db, campaign.id, days=7)
    db.commit()
    db.refresh(campaign)
    return _campaign_dict(campaign)


@router.post("/{campaign_id}/reject")
def reject_campaign(
    campaign_id: str,
    payload: RejectRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    campaign = _scoped_campaign(db, campaign_id, user.org_id)
    if campaign.status != "draft":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Campaign is not awaiting approval"
        )
    campaign.status = "rejected"
    db.add(
        Approval(
            campaign_id=campaign.id,
            decision="rejected",
            comment=payload.comment,
            user_id=user.id,
        )
    )
    write_audit(
        db,
        user.org_id,
        user.id,
        "campaign.rejected",
        "campaign",
        campaign.id,
        {
            "campaign_name": campaign.name,
            "message": f"Rejected campaign '{campaign.name}'",
            "comment": payload.comment,
        },
    )
    db.commit()
    db.refresh(campaign)
    return _campaign_dict(campaign)
