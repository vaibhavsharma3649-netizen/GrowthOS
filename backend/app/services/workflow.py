import asyncio
from datetime import datetime, timezone

from sqlalchemy import func

from app.db import SessionLocal
from app.models import Brand, ResearchReport, Task, TaskEvent
from app.services.research import run_research


def record_event(db, task, type_: str, message: str, payload: dict | None = None) -> TaskEvent:
    last = db.query(func.max(TaskEvent.seq)).filter(TaskEvent.task_id == task.id).scalar() or 0
    event = TaskEvent(
        task_id=task.id,
        seq=last + 1,
        type=type_,
        message=message,
        payload_json=payload or {},
    )
    db.add(event)
    db.flush()
    return event


class WorkflowRunner:
    def run(self, task_id: str) -> None:
        db = SessionLocal()
        task = None
        try:
            task = db.get(Task, task_id)
            if task is None:
                return
            if task.status == "cancelled":
                return
            task.status = "running"
            task.started_at = datetime.now(timezone.utc)
            record_event(db, task, "status", "Task started")
            db.commit()

            brand = db.get(Brand, task.brand_id)
            input_data = task.input_json or {}
            business_url = input_data.get("business_url") or brand.website_url

            db.refresh(task)
            if task.status == "cancelled":
                record_event(db, task, "status", "Task cancelled before research")
                db.commit()
                return

            record_event(
                db, task, "tool", f"Researching {business_url}", {"url": business_url}
            )
            db.commit()
            report = asyncio.run(
                run_research(db, brand, task.objective, business_url, task=task)
            )
            task.output_json = {
                "research_id": report.id,
                "simulated": report.simulated,
            }
            record_event(
                db,
                task,
                "artifact",
                "Research report ready",
                {"research_id": report.id, "simulated": report.simulated},
            )
            task.status = "completed"
            task.finished_at = datetime.now(timezone.utc)
            record_event(db, task, "status", "Task completed")
            db.commit()
        except Exception as exc:
            db.rollback()
            if task is not None:
                task = db.get(Task, task_id)
                if task is not None:
                    task.status = "failed"
                    task.error = str(exc)[:2000]
                    task.finished_at = datetime.now(timezone.utc)
                    record_event(db, task, "status", f"Task failed: {exc}", {"error": str(exc)})
                    db.commit()
        finally:
            db.close()


def run_task(task_id: str) -> None:
    WorkflowRunner().run(task_id)
