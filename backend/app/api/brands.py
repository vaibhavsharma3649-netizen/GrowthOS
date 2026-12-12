from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user, require_role
from app.models import Brand, User, Workspace
from app.schemas import BrandCreate, BrandOut

router = APIRouter(prefix="/api/brands", tags=["brands"])


def _owned_workspace(db: Session, workspace_id: str, org_id: str) -> Workspace:
    workspace = db.get(Workspace, workspace_id)
    if workspace is None or workspace.org_id != org_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    return workspace


@router.get("", response_model=list[BrandOut])
def list_brands(
    workspace_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Brand)
        .join(Workspace, Brand.workspace_id == Workspace.id)
        .filter(Workspace.org_id == user.org_id)
    )
    if workspace_id:
        query = query.filter(Brand.workspace_id == workspace_id)
    return query.order_by(Brand.created_at).all()


@router.post("", response_model=BrandOut, status_code=status.HTTP_201_CREATED)
def create_brand(
    payload: BrandCreate,
    user: User = Depends(require_role("owner", "admin")),
    db: Session = Depends(get_db),
):
    _owned_workspace(db, payload.workspace_id, user.org_id)
    website = payload.website_url.strip()
    if not website.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="website_url must start with http:// or https://",
        )
    brand = Brand(
        workspace_id=payload.workspace_id,
        name=payload.name.strip(),
        website_url=website,
        industry=payload.industry.strip(),
        brand_voice=payload.brand_voice.strip(),
        positioning=payload.positioning.strip(),
    )
    db.add(brand)
    db.commit()
    db.refresh(brand)
    return brand


@router.get("/{brand_id}", response_model=BrandOut)
def get_brand(
    brand_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = (
        db.query(Brand)
        .join(Workspace, Brand.workspace_id == Workspace.id)
        .filter(Brand.id == brand_id, Workspace.org_id == user.org_id)
        .first()
    )
    if brand is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
    return brand
