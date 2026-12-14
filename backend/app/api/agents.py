import re

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import get_current_user
from app.models import Agent, Brand, Conversation, Task, User, Workspace
from app.seed import ensure_builtin_agents
from app.services.agent_chat import chat_with_agent
from app.services.audit import write_audit
from app.services.supervisor import parse_mention
from app.services.workflow import run_task

router = APIRouter(prefix="/api", tags=["agents"])


class AgentCreate(BaseModel):
    name: str
    description: str = ""
    system_prompt: str = ""
    tools: list[str] = []
    output_kind: str = "text"
    provider: str = "demo"
    model: str = ""


class AgentPatch(BaseModel):
    name: str | None = None
    description: str | None = None
    system_prompt: str | None = None
    tools: list[str] | None = None
    is_enabled: bool | None = None


class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None
    brand_id: str | None = None


class SupervisorRequest(BaseModel):
    brand_id: str
    message: str


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "agent"


def _agent_dict(agent: Agent) -> dict:
    return {
        "id": agent.id,
        "org_id": agent.org_id,
        "workspace_id": agent.workspace_id,
        "name": agent.name,
        "slug": agent.slug,
        "description": agent.description,
        "system_prompt": agent.system_prompt,
        "tools": agent.tools_json,
        "output_kind": agent.output_kind,
        "provider": agent.provider,
        "model": agent.model,
        "is_builtin": agent.is_builtin,
        "is_enabled": agent.is_enabled,
        "created_at": agent.created_at,
    }


def _scoped_agent(db: Session, agent_id: str, org_id: str) -> Agent:
    agent = db.query(Agent).filter_by(id=agent_id, org_id=org_id).first()
    if agent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent not found")
    return agent


def _scoped_brand(db: Session, brand_id: str, org_id: str) -> Brand:
    brand = (
        db.query(Brand)
        .join(Workspace, Brand.workspace_id == Workspace.id)
        .filter(Brand.id == brand_id, Workspace.org_id == org_id)
        .first()
    )
    if brand is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Brand not found")
    return brand


def _default_brand(db: Session, org_id: str) -> Brand | None:
    return (
        db.query(Brand)
        .join(Workspace, Brand.workspace_id == Workspace.id)
        .filter(Workspace.org_id == org_id)
        .order_by(Brand.created_at)
        .first()
    )


@router.get("/agents")
def list_agents(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    ensure_builtin_agents(db, user.org_id, user.workspace_id)
    agents = (
        db.query(Agent)
        .filter_by(org_id=user.org_id)
        .order_by(Agent.is_builtin.desc(), Agent.name)
        .all()
    )
    return [_agent_dict(agent) for agent in agents]


@router.post("/agents", status_code=status.HTTP_201_CREATED)
def create_agent(
    payload: AgentCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    base = _slugify(payload.name)
    slug = base
    counter = 2
    while db.query(Agent).filter_by(org_id=user.org_id, slug=slug).first():
        slug = f"{base}-{counter}"
        counter += 1
    workspace_id = user.workspace_id
    agent = Agent(
        org_id=user.org_id,
        workspace_id=workspace_id,
        name=payload.name.strip(),
        slug=slug,
        description=payload.description.strip(),
        system_prompt=payload.system_prompt.strip(),
        tools_json=payload.tools,
        output_kind=payload.output_kind,
        provider=payload.provider,
        model=payload.model,
        is_builtin=False,
        is_enabled=True,
    )
    db.add(agent)
    db.flush()
    write_audit(
        db,
        user.org_id,
        user.id,
        "agent.created",
        "agent",
        agent.id,
        {"message": f"Created agent '{agent.name}'"},
    )
    db.commit()
    db.refresh(agent)
    return _agent_dict(agent)


@router.patch("/agents/{agent_id}")
def update_agent(
    agent_id: str,
    payload: AgentPatch,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    agent = _scoped_agent(db, agent_id, user.org_id)
    if payload.name is not None:
        agent.name = payload.name.strip()
    if payload.description is not None:
        agent.description = payload.description.strip()
    if payload.system_prompt is not None:
        agent.system_prompt = payload.system_prompt
    if payload.tools is not None:
        agent.tools_json = payload.tools
    if payload.is_enabled is not None:
        agent.is_enabled = payload.is_enabled
    write_audit(
        db,
        user.org_id,
        user.id,
        "agent.updated",
        "agent",
        agent.id,
        {"message": f"Updated agent '{agent.name}'"},
    )
    db.commit()
    db.refresh(agent)
    return _agent_dict(agent)


@router.delete("/agents/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_agent(
    agent_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    agent = _scoped_agent(db, agent_id, user.org_id)
    if agent.is_builtin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Built-in agents cannot be deleted"
        )
    agent_name = agent.name
    agent_id_val = agent.id
    db.delete(agent)
    write_audit(
        db,
        user.org_id,
        user.id,
        "agent.deleted",
        "agent",
        agent_id_val,
        {"message": f"Deleted agent '{agent_name}'"},
    )
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/agents/{agent_id}/chat")
def agent_chat(
    agent_id: str,
    payload: ChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    agent = _scoped_agent(db, agent_id, user.org_id)
    brand = (
        _scoped_brand(db, payload.brand_id, user.org_id)
        if payload.brand_id
        else _default_brand(db, user.org_id)
    )
    return chat_with_agent(
        db, agent, user, brand, payload.message, payload.conversation_id
    )


@router.get("/agents/{agent_id}/conversations")
def list_conversations(
    agent_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _scoped_agent(db, agent_id, user.org_id)
    rows = (
        db.query(Conversation)
        .filter_by(agent_id=agent_id, org_id=user.org_id)
        .order_by(Conversation.created_at.desc())
        .all()
    )
    return [
        {
            "id": row.id,
            "agent_id": row.agent_id,
            "title": row.title,
            "created_at": row.created_at,
        }
        for row in rows
    ]


@router.post("/supervisor/message")
def supervisor_message(
    payload: SupervisorRequest,
    background_tasks: BackgroundTasks,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not (payload.message or "").strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Message cannot be empty.",
        )
    brand = _scoped_brand(db, payload.brand_id, user.org_id)
    ensure_builtin_agents(db, user.org_id, user.workspace_id)
    agents = db.query(Agent).filter_by(org_id=user.org_id, is_enabled=True).all()
    agent = parse_mention(payload.message, agents)
    if agent is not None:
        result = chat_with_agent(db, agent, user, brand, payload.message)
        return {"mode": "agent", "agent": _agent_dict(agent), "reply": result}
    if payload.message.strip().startswith("@"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Unknown agent mention",
        )
    task = Task(
        org_id=user.org_id,
        workspace_id=brand.workspace_id,
        brand_id=brand.id,
        kind="campaign",
        status="queued",
        objective=payload.message,
        input_json={
            "business_url": brand.website_url,
            "objective": payload.message,
        },
        created_by=user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    background_tasks.add_task(run_task, task.id)
    return {"mode": "task", "task_id": task.id}
