from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import AuditLog, Task, TaskEvent, User

router = APIRouter(prefix="/api/activity", tags=["activity"])


@router.get("")
def activity(
    brand_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    rows = []
    audits = (
        db.query(AuditLog, User)
        .outerjoin(User, AuditLog.user_id == User.id)
        .filter(AuditLog.org_id == user.org_id)
        .order_by(AuditLog.created_at.desc())
        .limit(50)
        .all()
    )
    for audit, actor in audits:
        rows.append(
            {
                "action": audit.action,
                "entity_type": audit.entity_type,
                "entity_id": audit.entity_id,
                "meta": audit.meta_json,
                "user_email": actor.email if actor else None,
                "created_at": audit.created_at,
            }
        )

    event_query = (
        db.query(TaskEvent, Task, User)
        .join(Task, TaskEvent.task_id == Task.id)
        .outerjoin(User, Task.created_by == User.id)
        .filter(Task.org_id == user.org_id)
    )
    if brand_id:
        event_query = event_query.filter(Task.brand_id == brand_id)
    events = event_query.order_by(TaskEvent.created_at.desc()).limit(50).all()
    for event, task, creator in events:
        rows.append(
            {
                "action": f"task.{event.type}",
                "entity_type": "task",
                "entity_id": task.id,
                "meta": {
                    **(event.payload_json or {}),
                    "message": event.message,
                    "status": task.status,
                },
                "user_email": creator.email if creator else None,
                "created_at": event.created_at,
            }
        )

    rows.sort(key=lambda row: row["created_at"], reverse=True)
    return rows[:50]
