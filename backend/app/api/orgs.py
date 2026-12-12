from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user, require_role
from app.models import Organization, User, Workspace
from app.schemas import OrgSignup, OrgSignupResponse, WorkspaceCreate, WorkspaceOut
from app.security import create_access_token, hash_password

router = APIRouter(prefix="/api", tags=["orgs"])


@router.post("/orgs", response_model=OrgSignupResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: OrgSignup, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    if db.query(User).filter_by(email=email).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    org = Organization(name=payload.name.strip())
    db.add(org)
    db.flush()
    workspace = Workspace(org_id=org.id, name=payload.workspace_name.strip())
    db.add(workspace)
    db.flush()
    user = User(
        org_id=org.id,
        workspace_id=workspace.id,
        email=email,
        password_hash=hash_password(payload.password),
        role="owner",
    )
    db.add(user)
    db.commit()
    db.refresh(org)
    db.refresh(workspace)
    db.refresh(user)
    return {
        "org": org,
        "workspace": workspace,
        "user": user,
        "access_token": create_access_token(user),
    }


@router.get("/workspaces", response_model=list[WorkspaceOut])
def list_workspaces(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    return db.query(Workspace).filter_by(org_id=user.org_id).order_by(Workspace.created_at).all()


@router.post("/workspaces", response_model=WorkspaceOut, status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreate,
    user: User = Depends(require_role("owner", "admin")),
    db: Session = Depends(get_db),
):
    workspace = Workspace(org_id=user.org_id, name=payload.name.strip())
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    return workspace
