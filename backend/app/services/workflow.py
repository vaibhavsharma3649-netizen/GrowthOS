import asyncio
from datetime import datetime, timezone

from sqlalchemy import func

from app.db import SessionLocal
from app.models import Brand, Campaign, Creative, ResearchReport, Task, TaskEvent, Workspace
from app.services.creative import format_script, run_copy, run_copy_critic, run_script
from app.services.images import generate_image
from app.services.research import run_research
from app.services.strategy import run_strategy

LABELS = ["A", "B", "C"]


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


def build_campaign(db, brand, task, research, strategy, copies, images, script) -> Campaign:
    workspace = db.get(Workspace, brand.workspace_id)
    campaign = Campaign(
        org_id=workspace.org_id,
        workspace_id=brand.workspace_id,
        brand_id=brand.id,
        research_id=research.id,
        name=f"{brand.name}: {task.objective[:70]}",
        objective=task.objective,
        status="draft",
        strategy_json=strategy.model_dump(),
        sources_json=(research.output_json or {}).get("sources", []),
        simulated=bool(
            research.simulated or strategy.simulated or copies.simulated or script.simulated
        ),
    )
    db.add(campaign)
    db.flush()

    for index, variant in enumerate(copies.variants[:3]):
        db.add(
            Creative(
                campaign_id=campaign.id,
                kind="copy",
                variant_label=LABELS[index],
                headline=variant.headline,
                body=(f"Research finding used: {variant.research_finding}\n\n" if getattr(variant, "research_finding", "") else "") + variant.body,
                cta=variant.cta,
                provider="demo" if copies.simulated else "llm",
                is_simulated=copies.simulated,
            )
        )
    for index, (variant, image) in enumerate(zip(copies.variants[:3], images)):
        db.add(
            Creative(
                campaign_id=campaign.id,
                kind="image",
                variant_label=LABELS[index],
                headline=variant.headline,
                body=variant.body,
                cta=variant.cta,
                image_url=image.url,
                prompt=f"{variant.headline}. Clean B2B advertising visual, no embedded text.",
                provider=image.provider,
                is_simulated=image.is_simulated,
            )
        )
    db.add(
        Creative(
            campaign_id=campaign.id,
            kind="script",
            variant_label="30s reel",
            headline=script.title,
            body=format_script(script),
            cta=script.cta,
            prompt=f"30-second reel for {brand.name}: {task.objective}",
            provider="demo",
            is_simulated=script.simulated,
        )
    )
    db.flush()
    return campaign


async def _generate_images(prompts: list[str], brand, media_key: str, db=None, org_id: str | None = None):
    return await asyncio.gather(
        *[
            generate_image(prompt, brand, media_key, index, db=db, org_id=org_id)
            for index, prompt in enumerate(prompts)
        ]
    )


class WorkflowRunner:
    def run(self, task_id: str) -> None:
        db = SessionLocal()
        task = None
        try:
            task = db.get(Task, task_id)
            if task is None or task.status == "cancelled":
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

            record_event(db, task, "tool", f"Researching {business_url}", {"url": business_url})
            db.commit()
            research = asyncio.run(
                run_research(db, brand, task.objective, business_url, task=task)
            )
            record_event(
                db,
                task,
                "artifact",
                "Research report ready",
                {"research_id": research.id, "simulated": research.simulated},
            )
            db.commit()

            record_event(db, task, "tool", "Building strategy")
            db.commit()
            strategy = asyncio.run(run_strategy(db, brand, research, task.objective))
            record_event(
                db,
                task,
                "artifact",
                "Strategy ready",
                {"concepts": [concept.name for concept in strategy.concepts]},
            )
            db.commit()

            record_event(db, task, "tool", "Writing copy")
            db.commit()
            copies = asyncio.run(run_copy(db, brand, strategy, task.objective))
            copies = asyncio.run(run_copy_critic(db, brand, strategy, research, task.objective, copies, task=task))
            record_event(
                db,
                task,
                "artifact",
                "Copy ready",
                {"variants": len(copies.variants)},
            )
            db.commit()

            record_event(db, task, "tool", "Writing video script")
            db.commit()
            script = asyncio.run(run_script(db, brand, strategy, research, task.objective))
            record_event(
                db,
                task,
                "artifact",
                "Video script ready",
                {"title": script.title, "simulated": script.simulated},
            )
            db.commit()

            record_event(db, task, "tool", "Generating images")
            db.commit()
            prompts = [
                f"{variant.headline}. {brand.name}. Clean B2B advertising visual, no embedded text."
                for variant in copies.variants[:3]
            ]
            images = asyncio.run(_generate_images(prompts, brand, task.id, db=db, org_id=task.org_id))
            for index, image in enumerate(images):
                record_event(
                    db,
                    task,
                    "artifact",
                    f"Image {LABELS[index]} ready",
                    {"provider": image.provider, "url": image.url, "simulated": image.is_simulated},
                )
            db.commit()

            campaign = build_campaign(db, brand, task, research, strategy, copies, images, script)
            record_event(
                db,
                task,
                "artifact",
                "Campaign draft ready",
                {"campaign_id": campaign.id, "simulated": campaign.simulated},
            )
            task.output_json = {
                "research_id": research.id,
                "campaign_id": campaign.id,
                "simulated": campaign.simulated,
            }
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
