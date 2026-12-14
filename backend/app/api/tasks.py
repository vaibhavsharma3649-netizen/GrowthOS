from urllib.parse import urlparse

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from pydantic import BaseModel, field_validator
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Brand, ResearchReport, Task, TaskEvent, User, Workspace
from app.services.workflow import run_task

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class TaskCreate(BaseModel):
    brand_id: str
    objective: str
    business_url: str | None = None

    @field_validator("objective")
    @classmethod
    def validate_objective(cls, value: str) -> str:
        cleaned = (value or "").strip()
        if not cleaned:
            raise ValueError("Objective cannot be empty.")
        return cleaned

    @field_validator("business_url")
    @classmethod
    def validate_business_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Business URL cannot be empty.")
        parsed = urlparse(cleaned)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
            raise ValueError("Business URL must be a valid http(s) URL.")
        return cleaned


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


def _payload(db: Session, task: Task, include_events: bool = True) -> dict:
    events = []
    research = None
    if include_events:
        rows = (
            db.query(TaskEvent)
            .filter_by(task_id=task.id)
            .order_by(TaskEvent.seq)
            .all()
        )
        events = [
            {
                "id": event.id,
                "seq": event.seq,
                "type": event.type,
                "message": event.message,
                "payload": event.payload_json,
                "created_at": event.created_at,
            }
            for event in rows
        ]
        report = db.query(ResearchReport).filter_by(task_id=task.id).first()
        if report is not None:
            research = {
                "id": report.id,
                "simulated": report.simulated,
                **report.output_json,
            }
    return {
        "id": task.id,
        "brand_id": task.brand_id,
        "kind": task.kind,
        "status": task.status,
        "objective": task.objective,
        "input": task.input_json,
        "output": task.output_json,
        "error": task.error,
        "created_at": task.created_at,
        "started_at": task.started_at,
        "finished_at": task.finished_at,
        "events": events,
        "research": research,
    }


@router.post("", status_code=status.HTTP_202_ACCEPTED)
def create_task(
    payload: TaskCreate,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = _owned_brand(db, payload.brand_id, user.org_id)
    task = Task(
        org_id=user.org_id,
        workspace_id=brand.workspace_id,
        brand_id=brand.id,
        kind="campaign",
        status="queued",
        objective=payload.objective,
        input_json={
            "business_url": payload.business_url or brand.website_url,
            "objective": payload.objective,
        },
        created_by=user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    background_tasks.add_task(run_task, task.id)
    return _payload(db, task, include_events=False)


@router.get("")
def list_tasks(
    brand_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Task).filter_by(org_id=user.org_id)
    if brand_id:
        query = query.filter_by(brand_id=brand_id)
    tasks = query.order_by(Task.created_at.desc()).all()
    return [_payload(db, task, include_events=False) for task in tasks]


@router.get("/{task_id}")
def get_task(
    task_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter_by(id=task_id, org_id=user.org_id).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return _payload(db, task)


@router.post("/{task_id}/cancel")
def cancel_task(
    task_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = db.query(Task).filter_by(id=task_id, org_id=user.org_id).first()
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    if task.status in {"completed", "failed", "cancelled"}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Task already finished")
    task.status = "cancelled"
    db.commit()
    db.refresh(task)
    return _payload(db, task, include_events=False)
