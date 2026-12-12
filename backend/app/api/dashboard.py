from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Brand, User, Workspace
from app.services.metrics import dashboard_for_brand

router = APIRouter(prefix="/api/brands", tags=["dashboard"])


@router.get("/{brand_id}/dashboard")
def dashboard(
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
    return dashboard_for_brand(db, brand)
